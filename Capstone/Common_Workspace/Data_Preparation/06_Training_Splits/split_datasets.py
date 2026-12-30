"""Export Random, Word-length, and Project-holdout datasets for training."""

from __future__ import annotations

import argparse
import ast
import csv
import io
import json
from pathlib import Path
import textwrap
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent
PARTS = ("train", "val", "test")
FIELDS = ("req_id", "project_id", "requirement_text", "label", "valid_labels",
          "word_count_before", "word_count_after", "processed_text")
REPAIR_FIELDS = ("swap", "target_split", "label", "donor_split", "donor_req_id", "exchange_req_id")
WORD_MOVE_FIELDS = ("move", "req_id", "source_split", "target_split", "label", "word_count_after", "initial_split", "distance_from_target_range")


def code_order(code):
    return tuple(int(value) for value in code.split("."))


def load_inputs():
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
    taxonomy = json.loads((ROOT / "input/taxonomy_reduced.json").read_text(encoding="utf-8-sig"))
    holdout = json.loads((ROOT / "input/project_holdout.json").read_text(encoding="utf-8-sig"))
    codes = sorted((node["code"] for node in taxonomy["nodes"]), key=code_order)
    if not codes or len(codes) != len(set(codes)):
        raise ValueError("Taxonomy codes must be nonempty and unique.")
    indices = {code: index for index, code in enumerate(codes)}
    for code in codes:
        parent = code.rpartition(".")[0]
        if parent and parent not in indices:
            raise ValueError(f"Missing parent of {code} in the taxonomy.")
    with (ROOT / "input/main_processed.csv").open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS).issubset(reader.fieldnames or []):
            raise ValueError("Missing processed dataset columns.")
        rows = list(reader)
    if not rows:
        raise ValueError("The main dataset is empty.")
    labels = np.zeros((len(rows), len(codes)), dtype=np.int64)
    seen = set()
    for index, row in enumerate(rows):
        if None in row or any(row.get(field) is None for field in FIELDS):
            raise ValueError(f"Malformed dataset row {index + 1}.")
        for field in ("req_id", "word_count_before", "word_count_after"):
            value = int(row[field])
            if str(value) != row[field] or value < 0:
                raise ValueError(f"Invalid {field} at row {index + 1}.")
            row[field] = value
        if row["req_id"] in seen or row["req_id"] < 1:
            raise ValueError("Requirement IDs must be positive and unique.")
        seen.add(row["req_id"])
        if not row["project_id"].strip() or not row["processed_text"].strip() or not row["requirement_text"].strip():
            raise ValueError(f"Missing project or text at row {index + 1}.")
        if row["word_count_before"] != len(row["requirement_text"].split()) or row["word_count_after"] != len(row["processed_text"].split()):
            raise ValueError(f"Word counts do not match text at row {index + 1}.")
        leafs = ast.literal_eval(row["valid_labels"])
        if not isinstance(leafs, list) or not leafs or any(not isinstance(code, str) or code not in indices for code in leafs):
            raise ValueError(f"Invalid labels at row {index + 1}.")
        if set(leafs) != set(row["label"].split(",")):
            raise ValueError(f"Label columns disagree at row {index + 1}.")
        for code in leafs:
            pieces = code.split(".")
            for depth in range(1, len(pieces) + 1):
                labels[index, indices[".".join(pieces[:depth])]] = 1
    rows = [{field: row[field] for field in FIELDS} for row in rows]
    minima = np.array([config["minimum_label_support"][part] for part in PARTS], dtype=np.int64)
    if np.any(minima < 1) or np.any(labels.sum(axis=0) < minima.sum()):
        raise ValueError("The dataset cannot meet the configured label support minima.")
    return config, holdout, codes, rows, labels, minima


def counts_by_partition(assignment, labels):
    return np.stack([labels[assignment == part].sum(axis=0) for part in range(3)])


def repair_random(assignment, labels, minima, codes, rows, seed):
    """Use deterministic pair swaps that strictly reduce coverage deficits."""
    counts = counts_by_partition(assignment, labels)
    initial = counts.copy()
    permutation = np.random.RandomState(seed).permutation(len(rows))
    priority = np.empty(len(rows), dtype=np.int64)
    priority[permutation] = np.arange(len(rows))
    global_support = labels.sum(axis=0)
    log = []
    while True:
        deficits = np.maximum(minima[:, None] - counts, 0)
        if not deficits.any():
            return assignment, initial, log
        target, label = min(
            map(tuple, np.argwhere(deficits > 0)),
            key=lambda pair: (global_support[pair[1]], pair[0], pair[1]),
        )
        donors = np.flatnonzero((assignment != target) & (labels[:, label] == 1))
        donors = sorted(donors, key=lambda index: (
            -int(labels[index, deficits[target] > 0].sum()), int(priority[index])
        ))
        partners = np.flatnonzero(assignment == target)
        swapped = False
        for donor in donors:
            source = int(assignment[donor])
            delta = labels[donor] - labels[partners]
            new_target = counts[target] + delta
            new_source = counts[source] - delta
            target_deficits = np.maximum(minima[target] - new_target, 0)
            source_deficits = np.maximum(minima[source] - new_source, 0)
            gains = deficits[target].sum() + deficits[source].sum() - target_deficits.sum(axis=1) - source_deficits.sum(axis=1)
            valid = (np.all(target_deficits <= deficits[target], axis=1)
                     & np.all(source_deficits <= deficits[source], axis=1) & (gains > 0))
            choices = np.flatnonzero(valid)
            if not len(choices):
                continue
            position = min(choices, key=lambda pos: (-int(gains[pos]), int(priority[partners[pos]])))
            partner = int(partners[position])
            counts[target] = new_target[position]
            counts[source] = new_source[position]
            assignment[donor], assignment[partner] = target, source
            log.append({
                "swap": len(log) + 1, "target_split": PARTS[target], "label": codes[label],
                "donor_split": PARTS[source], "donor_req_id": rows[donor]["req_id"],
                "exchange_req_id": rows[partner]["req_id"],
            })
            swapped = True
            break
        if not swapped:
            raise ValueError("No safe pair swap found; no incomplete split will be exported.")


def random_split(config, labels, minima, codes, rows):
    settings = config["random"]
    train_ratio, val_ratio, test_ratio = [float(settings[f"{part}_ratio"]) for part in PARTS]
    if any(value <= 0 for value in (train_ratio, val_ratio, test_ratio)) or abs(train_ratio + val_ratio + test_ratio - 1) > 1e-12:
        raise ValueError("Random ratios must be positive and sum to 1.")
    seed = int(settings["seed"])
    train, temporary = train_test_split(np.arange(len(rows)), test_size=1 - train_ratio, random_state=seed, shuffle=True)
    val, test = train_test_split(temporary, test_size=test_ratio / (val_ratio + test_ratio), random_state=seed, shuffle=True)
    assignment = np.empty(len(rows), dtype=np.int64)
    for part, indices in enumerate((train, val, test)):
        assignment[indices] = part
    original_sizes = np.bincount(assignment, minlength=3)
    assignment, initial, log = repair_random(assignment, labels, minima, codes, rows, seed)
    if not np.array_equal(original_sizes, np.bincount(assignment, minlength=3)):
        raise AssertionError("Pair swaps changed split sizes.")
    return assignment, initial, log


def project_split(holdout, rows):
    groups = [set(holdout[f"{part}_projects"]) for part in PARTS]
    if any(not group for group in groups) or any(groups[a] & groups[b] for a, b in ((0, 1), (0, 2), (1, 2))):
        raise ValueError("Project partitions must be nonempty and disjoint.")
    if set.union(*groups) != {row["project_id"] for row in rows}:
        raise ValueError("Project assignment does not cover exactly the dataset projects.")
    assignment = np.array([next(part for part, group in enumerate(groups) if row["project_id"] in group) for row in rows], dtype=np.int64)
    for part, name in enumerate(PARTS):
        if int((assignment == part).sum()) != holdout["expected_requirements"][name]:
            raise ValueError(f"Requirement count changed for project holdout {name}.")
    return assignment


def word_length_split(config, labels, minima, codes, rows):
    """Apply reviewed length bounds, then repair coverage using safe moves.

    Following the original grouped split, repair training coverage first and
    prefer training donors for validation/test. Unlike an unchecked transfer,
    a move may not introduce or increase any donor-side coverage deficit.
    If training cannot safely donate, try the other evaluation partition.
    """
    settings = config["word_length"]
    lower = settings["validation_max_words"]
    upper = settings["train_max_words"]
    limit = settings["max_moves_per_label"]
    if any(type(value) is not int for value in (lower, upper, limit, settings["seed"])) or not 0 < lower < upper or limit < 1:
        raise ValueError("Word-length bounds, seed, and transfer limit must be valid integers.")
    lengths = np.array([row["word_count_after"] for row in rows], dtype=np.int64)
    assignment = np.where(lengths <= lower, 1, np.where(lengths <= upper, 0, 2))
    initial_assignment = assignment.copy()
    counts = counts_by_partition(assignment, labels)
    initial_counts = counts.copy()
    if not all((assignment == part).any() for part in range(3)):
        raise ValueError("The selected word-length bounds create an empty partition.")
    global_support = labels.sum(axis=0)
    permutation = np.random.RandomState(settings["seed"]).permutation(len(rows))
    priority = np.empty(len(rows), dtype=np.int64)
    priority[permutation] = np.arange(len(rows))
    moved_per_label = np.zeros(len(codes), dtype=np.int64)
    log = []

    def distance_to_target(index, target):
        words = int(lengths[index])
        if target == 0:
            return max(lower + 1 - words, words - upper, 0)
        if target == 1:
            return max(words - lower, 0)
        return max(upper + 1 - words, 0)

    while True:
        deficits = np.maximum(minima[:, None] - counts, 0)
        if not deficits.any():
            return assignment, {"initial_assignment": initial_assignment, "initial_counts": initial_counts,
                                "moves": log, "lower": lower, "upper": upper}
        # Resolve training deficits before repairing the evaluation partitions.
        targets = np.argwhere(deficits > 0)
        if deficits[0].any():
            targets = targets[targets[:, 0] == 0]
        target, label = min(map(tuple, targets), key=lambda pair: (global_support[pair[1]], pair[0], pair[1]))
        if moved_per_label[label] >= limit:
            raise ValueError(f"Word-length transfer limit reached for {codes[label]}; no incomplete split will be exported.")
        source_order = (1, 2) if target == 0 else ((0, 2) if target == 1 else (0, 1))
        donors = np.flatnonzero((assignment != target) & (labels[:, label] == 1))
        safe = []
        for donor in donors:
            source = int(assignment[donor])
            after = np.maximum(minima[source] - (counts[source] - labels[donor]), 0)
            if np.all(after <= deficits[source]):
                safe.append(int(donor))
        if not safe:
            raise ValueError(f"No safe Word-length donor for {codes[label]} in {PARTS[target]}; no incomplete split will be exported.")
        donor = min(safe, key=lambda index: (
            source_order.index(int(assignment[index])), distance_to_target(index, target),
            -int(labels[index, deficits[target] > 0].sum()), int(priority[index])))
        source = int(assignment[donor])
        counts[source] -= labels[donor]
        counts[target] += labels[donor]
        assignment[donor] = target
        moved_per_label[label] += 1
        log.append({"move": len(log) + 1, "req_id": rows[donor]["req_id"],
                    "source_split": PARTS[source], "target_split": PARTS[target], "label": codes[label],
                    "word_count_after": int(lengths[donor]), "initial_split": PARTS[initial_assignment[donor]],
                    "distance_from_target_range": distance_to_target(donor, target)})


def validate_split(assignment, labels, minima):
    if assignment.shape != (len(labels),) or not np.isin(assignment, (0, 1, 2)).all():
        raise ValueError("Every requirement must belong to exactly one partition.")
    counts = counts_by_partition(assignment, labels)
    if np.any(counts < minima[:, None]):
        raise ValueError("A split violates label support constraints.")
    return counts


def write_bytes(path, content):
    if not path.is_file() or path.read_bytes() != content:
        path.write_bytes(content)


def write_csv(path, fields, rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    write_bytes(path, buffer.getvalue().encode("utf-8-sig"))


def write_excel(path, rows):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Sheet1"
    sheet.append(FIELDS)
    sheet.freeze_panes = "C2"
    sheet.sheet_view.showGridLines = False
    widths = (10, 12, 60, 20, 30, 24, 24, 70)
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[sheet.cell(1, index).column_letter].width = width
        header = sheet.cell(1, index)
        header.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        header.fill = PatternFill("solid", fgColor="29465B")
        header.alignment = Alignment(horizontal="center", vertical="center")
    sheet.row_dimensions[1].height = 25
    for index, row in enumerate(rows, start=2):
        sheet.append([row[field] for field in FIELDS])
        lines = 1
        for column, field in enumerate(FIELDS, start=1):
            cell = sheet.cell(index, column)
            cell.font = Font(name="Arial", size=10)
            is_number = field in ("req_id", "word_count_before", "word_count_after")
            if not is_number:
                cell.data_type = "s"
            cell.alignment = Alignment(horizontal="right" if is_number else "left", vertical="center", wrap_text=True)
            cell.number_format = "0" if is_number else "@"
            lines = max(lines, len(textwrap.wrap(str(cell.value), width=int(widths[column - 1]) - 3)) or 1)
        sheet.row_dimensions[index].height = 15 * lines + 5
    sheet.auto_filter.ref = sheet.dimensions
    workbook.properties.creator = ""
    workbook.properties.lastModifiedBy = ""
    buffer = io.BytesIO()
    workbook.save(buffer)
    workbook.close()
    # Export dataset values without document creation/modification dates.
    output = io.BytesIO()
    with ZipFile(io.BytesIO(buffer.getvalue())) as source, ZipFile(output, "w") as target:
        for info in source.infolist():
            content = source.read(info.filename)
            if info.filename == "docProps/core.xml":
                xml = ET.fromstring(content)
                for element in list(xml):
                    if element.tag.rsplit("}", 1)[-1] in {"created", "modified"}:
                        xml.remove(element)
                content = ET.tostring(xml, encoding="utf-8")
            target.writestr(info, content)
    write_bytes(path, output.getvalue())


def build_report(rows, plans, minima, codes, initial, repairs, holdout, word_details):
    lines = ["# Kết quả chia dữ liệu", "", f"- Dataset: {len(rows)} requirement, {len({row['project_id'] for row in rows})} dự án.",
             f"- Số mã trong taxonomy: {len(codes)}.", f"- Điều kiện hỗ trợ nhãn train/val/test: {'–'.join(str(value) for value in minima)}.", "",
             "| Cách chia | Tập | Requirement | Tỷ lệ | Số dự án | Nhãn có mặt | Hỗ trợ nhãn nhỏ nhất |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for strategy, (assignment, counts) in plans.items():
        for part, name in enumerate(PARTS):
            selected = np.flatnonzero(assignment == part)
            lines.append(f"| {strategy} | {name} | {len(selected)} | {len(selected)/len(rows):.4%} | "
                         f"{len({rows[i]['project_id'] for i in selected})} | {int((counts[part] > 0).sum())}/{len(codes)} | {int(counts[part].min())} |")
    lines += ["", "## Điều chỉnh độ phủ Random", "",
              f"- Số ô nhãn/tập chưa đạt điều kiện ở bộ chia ban đầu: {int((initial < minima[:, None]).sum())}.",
              f"- Số lần hoán đổi: {len(repairs)}. Mỗi lần đổi một câu giữa hai tập, giữ nguyên số câu từng tập.",
              "", "## Project-holdout", "", f"- Phương án: {holdout['test_id']}."]
    for part in PARTS:
        lines.append(f"- Dự án {part}: {', '.join(holdout[f'{part}_projects'])}.")
    lines += ["", "## Word-length", "",
              f"- Khoảng ban đầu: validation ≤{word_details['lower']} từ; train {word_details['lower'] + 1}–{word_details['upper']} từ; test ≥{word_details['upper'] + 1} từ.",
              f"- Số ô nhãn/tập chưa đạt điều kiện ban đầu: {int((word_details['initial_counts'] < minima[:, None]).sum())}.",
              f"- Số lần chuyển để bổ sung độ phủ: {len(word_details['moves'])}.", "",
              "| Tập | Số câu ban đầu | Số câu cuối | Min / Median / Max cuối | Câu cuối ngoài khoảng ban đầu | Tỷ lệ trong khoảng |",
              "|---|---:|---:|---|---:|---:|"]
    lengths = np.array([row['word_count_after'] for row in rows])
    assignment = plans['word_length'][0]
    initial_assignment = word_details['initial_assignment']
    for part, name in enumerate(PARTS):
        values = lengths[assignment == part]
        in_range = ((values > word_details['lower']) & (values <= word_details['upper'])) if part == 0 else (
            values <= word_details['lower'] if part == 1 else values > word_details['upper'])
        outside = int((~in_range).sum())
        lines.append(f"| {name} | {int((initial_assignment == part).sum())} | {len(values)} | "
                     f"{int(values.min())} / {np.median(values):g} / {int(values.max())} | {outside} | {in_range.mean():.2%} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    if args.output_dir.resolve().is_relative_to((ROOT / "input").resolve()):
        parser.error("Output must be outside input/")
    config, holdout, codes, rows, labels, minima = load_inputs()
    random_assignment, initial, repairs = random_split(config, labels, minima, codes, rows)
    length_assignment, word_details = word_length_split(config, labels, minima, codes, rows)
    assignments = {"random": random_assignment, "project_holdout": project_split(holdout, rows), "word_length": length_assignment}
    plans = {name: (assignment, validate_split(assignment, labels, minima)) for name, assignment in assignments.items()}
    support_rows = []
    for strategy, (assignment, counts) in plans.items():
        destination = args.output_dir / strategy
        destination.mkdir(parents=True, exist_ok=True)
        for part, name in enumerate(PARTS):
            selected = [row for index, row in enumerate(rows) if assignment[index] == part]
            write_excel(destination / f"{name}.xlsx", selected)
        for column, code in enumerate(codes):
            support_rows.append({"strategy": strategy, "label": code, "level": len(code.split(".")),
                                 **{part: int(counts[index, column]) for index, part in enumerate(PARTS)}})
        print(f"{strategy}: " + "/".join(str(int((assignment == part).sum())) for part in range(3)))
    vocab = args.output_dir / "label_vocab"
    vocab.mkdir(parents=True, exist_ok=True)
    for level in (1, 2, 3):
        content = "\n".join(code for code in codes if len(code.split(".")) == level) + "\n"
        write_bytes(vocab / f"labels_L{level}.txt", content.encode("utf-8"))
    write_csv(args.output_dir / "label_support.csv", ("strategy", "label", "level", *PARTS), support_rows)
    write_csv(args.output_dir / "random_repairs.csv", REPAIR_FIELDS, repairs)
    write_csv(args.output_dir / "word_length_repairs.csv", WORD_MOVE_FIELDS, word_details['moves'])
    write_bytes(args.output_dir / "split_report.md", build_report(rows, plans, minima, codes, initial, repairs, holdout, word_details).encode("utf-8"))
    print(f"Random coverage repair: {len(repairs)} pair swaps.")
    print(f"Word-length coverage repair: {len(word_details['moves'])} transfers.")
    print(f"Output: {args.output_dir}")


if __name__ == "__main__":
    main()
