"""Find project-disjoint train-validation partitions nearest a configured ratio."""

from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
FIELDS = (
    "test_id", "train_projects", "validation_projects", "test_projects",
    "train_requirements", "validation_requirements", "test_requirements",
    "train_ratio_total", "validation_ratio_total", "test_ratio_total",
    "train_ratio_development", "validation_ratio_development",
    "validation_target_requirements", "validation_absolute_deviation_requirements",
    "feasible_partition_count", "optimal_partition_count", "tie_break_seed",
)
SUPPORT_FIELDS = ("test_id", "label", "train_support", "validation_support", "test_support")


def read_csv(path, required):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError(f"Missing required columns in {path.name}.")
        rows = list(reader)
    if not rows:
        raise ValueError(f"Empty input: {path.name}.")
    if any(None in row or any(row.get(key) is None for key in required) for row in rows):
        raise ValueError(f"Invalid CSV row in {path.name}.")
    return rows


def order(code):
    return tuple(int(part) for part in code.split("."))


def load_inputs():
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
    ratios = config["train_validation_ratio"]
    fractions = []
    for name in ("train", "validation"):
        if type(ratios[name]) not in (int, float):
            raise ValueError("Split ratios must be numbers.")
        value = Fraction(str(ratios[name]))
        if not 0 < value < 1:
            raise ValueError("Split ratios must be between zero and one.")
        fractions.append(value)
    if sum(fractions) != 1:
        raise ValueError("Train and validation ratios must sum to one.")
    if type(config["tie_break_seed"]) is not int:
        raise ValueError("tie_break_seed must be an integer.")
    taxonomy = json.loads((ROOT / "input" / "taxonomy_reduced.json").read_text(encoding="utf-8-sig"))
    codes = sorted((node["code"] for node in taxonomy["nodes"]), key=order)
    if not codes or len(codes) != len(set(codes)):
        raise ValueError("Taxonomy codes must be nonempty and unique.")
    for code in codes:
        if not re.fullmatch(r"[12](?:\.[1-9][0-9]*){0,2}", code):
            raise ValueError(f"Invalid taxonomy code: {code}.")
        if "." in code and code.rsplit(".", 1)[0] not in codes:
            raise ValueError(f"Missing taxonomy parent: {code}.")
    minimums = taxonomy["minimum_label_support"]
    if any(type(minimums.get(s)) is not int or minimums[s] < 1 for s in ("train", "validation", "test")):
        raise ValueError("Minimum label support must be positive integers.")
    rows = read_csv(ROOT / "input" / "dataset_reduced.csv", ("project_id", "requirement", "label"))
    sizes, support = Counter(), defaultdict(Counter)
    for number, row in enumerate(rows, 2):
        project = row["project_id"]
        if not re.fullmatch(r"[1-9][0-9]*", project) or not row["requirement"].strip():
            raise ValueError(f"CSV row {number}: invalid project or empty requirement.")
        direct = [code.strip() for code in row["label"].split(",")]
        if any(code not in codes for code in direct):
            raise ValueError(f"CSV row {number}: invalid or zero label.")
        expanded = {".".join(code.split(".")[:i]) for code in direct
                    for i in range(1, len(code.split(".")) + 1)}
        sizes[project] += 1
        support[project].update(expanded)
    observed = set().union(*(set(counts) for counts in support.values()))
    if observed != set(codes):
        raise ValueError("Observed labels do not match the reduced taxonomy.")
    for node in taxonomy["nodes"]:
        code = node["code"]
        if (sum(counts[code] for counts in support.values()) != node["requirements"]
                or sum(counts[code] > 0 for counts in support.values()) != node["projects"]):
            raise ValueError(f"Taxonomy support differs from the dataset: {code}.")
    groups = read_csv(ROOT / "input" / "feasible_test_groups.csv", (
        "test_id", "test_projects", "test_project_count", "test_requirements", "test_ratio",
    ))
    verified = {group["test_id"]: group for group in taxonomy["verified_test_groups"]}
    if len(verified) != len(taxonomy["verified_test_groups"]):
        raise ValueError("Duplicate verified test group identifiers.")
    seen_ids, seen_sets = set(), set()
    for group in groups:
        test = group["test_projects"].split(",")
        if (not test or len(test) != len(set(test)) or not set(test).issubset(sizes)
                or test != sorted(test, key=int)):
            raise ValueError("Invalid test project list.")
        key, test_id = tuple(test), group["test_id"]
        if test_id in seen_ids or key in seen_sets:
            raise ValueError("Repeated test identifier or project group.")
        seen_ids.add(test_id)
        seen_sets.add(key)
        n = sum(sizes[p] for p in test)
        ratio = n / len(rows)
        bounds = taxonomy["test_requirement_ratio"]
        reference = verified.get(test_id)
        if (reference is None or test != reference["test_projects"]
                or n != reference["test_requirements"]
                or int(group["test_requirements"]) != n
                or int(group["test_project_count"]) != len(test)
                or len(test) not in taxonomy["test_project_counts"]
                or not bounds["min"] <= ratio <= bounds["max"]
                or abs(float(group["test_ratio"]) - ratio) > 1e-9):
            raise ValueError(f"Test group does not match the verified source: {test_id}.")
        if any(sum(support[p][code] for p in test) < minimums["test"] for code in codes):
            raise ValueError(f"Test support is insufficient: {test_id}.")
    if seen_ids != set(verified):
        raise ValueError("Candidate CSV and taxonomy contain different test groups.")
    groups.sort(key=lambda group: group["test_id"])
    return config, fractions[1], taxonomy, codes, rows, sizes, support, groups


def choose_partition(projects, sizes, support, codes, train_min, validation_min, ratio, seed):
    """Exhaust all feasible subsets; use the seed only among exact size ties."""
    # Equal support thresholds make ancestor bounds redundant when a retained
    # descendant is constrained. The selected result is checked on ALL codes.
    frontier = [code for code in codes if not any(other.startswith(code + ".") for other in codes)]
    frequency = {code: sum(support[p][code] > 0 for p in projects) for code in frontier}
    ordered = sorted(projects, key=lambda p: (
        -sum(1 / max(1, frequency[c]) for c in frontier if support[p][c]), int(p),
    ))
    values = [[support[p][code] for code in frontier] for p in ordered]
    suffix = [[0] * len(frontier) for _ in range(len(ordered) + 1)]
    for i in range(len(ordered) - 1, -1, -1):
        suffix[i] = [a + b for a, b in zip(suffix[i + 1], values[i])]
    upper = [total - train_min for total in suffix[0]]
    development_n = sum(sizes[p] for p in projects)
    chosen, validation_support = [], [0] * len(frontier)
    best_cost, optimal, feasible = None, [], 0

    def visit(index, validation_n):
        nonlocal best_cost, optimal, feasible
        if any(value > limit or value + available < validation_min
               for value, limit, available in zip(validation_support, upper, suffix[index])):
            return
        if index == len(ordered):
            if not chosen or len(chosen) == len(ordered):
                return
            feasible += 1
            # Integer arithmetic gives equal treatment to deviations above
            # and below the target; no floating-point tie tolerance is used.
            cost = abs(validation_n * ratio.denominator - development_n * ratio.numerator)
            if best_cost is None or cost < best_cost:
                best_cost, optimal = cost, []
            if cost == best_cost:
                optimal.append(tuple(sorted(chosen, key=int)))
            return
        project = ordered[index]
        visit(index + 1, validation_n)
        chosen.append(project)
        for j, count in enumerate(values[index]):
            validation_support[j] += count
        visit(index + 1, validation_n + sizes[project])
        for j, count in enumerate(values[index]):
            validation_support[j] -= count
        chosen.pop()

    visit(0, 0)
    if not optimal:
        raise ValueError("No feasible train-validation partition exists.")
    optimal.sort(key=lambda ids: tuple(map(int, ids)))
    validation = list(random.Random(seed).choice(optimal)) if len(optimal) > 1 else list(optimal[0])
    train = sorted(set(projects) - set(validation), key=int)
    return train, validation, feasible, len(optimal)


def build_report(records, n, config, minimums):
    train = Fraction(str(config["train_validation_ratio"]["train"]))
    validation = Fraction(str(config["train_validation_ratio"]["validation"]))
    lines = [
        "# Kết quả chia train–validation theo dự án", "",
        f"- Dataset: {n:,} requirement; {len(records)} nhóm test.",
        f"- Tỷ lệ mục tiêu trên phần ngoài test: train {float(train):.0%}, validation {float(validation):.0%}.",
        f"- Hỗ trợ tối thiểu từng mã: train {minimums['train']}, validation {minimums['validation']}, test {minimums['test']} requirement.",
        f"- Seed xử lý đồng hạng: {config['tie_break_seed']}.", "",
        "| Nhóm test | Câu train | Câu validation | Câu test | Train / toàn bộ | Validation / toàn bộ | Test / toàn bộ | Validation / ngoài test | Độ lệch mục tiêu (câu) | Cách chia khả thi | Cách cùng gần mục tiêu nhất |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in records:
        lines.append(f"| {r['test_id']} | {r['train_requirements']} | {r['validation_requirements']} | "
                     f"{r['test_requirements']} | {float(r['train_ratio_total']):.2%} | "
                     f"{float(r['validation_ratio_total']):.2%} | {float(r['test_ratio_total']):.2%} | "
                     f"{float(r['validation_ratio_development']):.2%} | "
                     f"{float(r['validation_absolute_deviation_requirements']):.2f} | "
                     f"{r['feasible_partition_count']} | {r['optimal_partition_count']} |")
    lines += ["", "Mỗi dòng là một bộ chia cho nhóm test tương ứng. Độ lệch mục tiêu là trị tuyệt đối "
              "của số câu validation thực tế trừ số câu validation mục tiêu; số mục tiêu có thể là số thập phân. "
              "Hỗ trợ từng mã được ghi tại `label_support.csv`.", ""]
    return "\n".join(lines)


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    config, ratio, taxonomy, codes, rows, sizes, support, groups = load_inputs()
    minimums = taxonomy["minimum_label_support"]
    records, label_records = [], []
    for group in groups:
        test = group["test_projects"].split(",")
        remaining = sorted(set(sizes) - set(test), key=int)
        train, validation, feasible, optimal = choose_partition(
            remaining, sizes, support, codes, minimums["train"], minimums["validation"],
            ratio, config["tie_break_seed"],
        )
        parts = {"train": train, "validation": validation, "test": test}
        assigned = [p for projects in parts.values() for p in projects]
        if len(assigned) != len(set(assigned)) or set(assigned) != set(sizes):
            raise AssertionError("Partitions overlap or do not cover all projects.")
        counts = {split: sum(sizes[p] for p in projects) for split, projects in parts.items()}
        if sum(counts.values()) != len(rows):
            raise AssertionError("Partition sizes do not match the dataset.")
        for code in codes:
            counts_by_split = {split: sum(support[p][code] for p in projects)
                               for split, projects in parts.items()}
            if any(counts_by_split[s] < minimums[s] for s in parts):
                raise AssertionError(f"A selected partition fails support for {code}.")
            label_records.append({"test_id": group["test_id"], "label": code,
                                  **{f"{s}_support": counts_by_split[s] for s in parts}})
        development_n = counts["train"] + counts["validation"]
        target = development_n * ratio
        record = {
            "test_id": group["test_id"], **{f"{s}_projects": ",".join(ps) for s, ps in parts.items()},
            **{f"{s}_requirements": counts[s] for s in parts},
            **{f"{s}_ratio_total": f"{counts[s] / len(rows):.10f}" for s in parts},
            "train_ratio_development": f"{counts['train'] / development_n:.10f}",
            "validation_ratio_development": f"{counts['validation'] / development_n:.10f}",
            "validation_target_requirements": f"{float(target):.10f}",
            "validation_absolute_deviation_requirements": f"{float(abs(counts['validation'] - target)):.10f}",
            "feasible_partition_count": feasible, "optimal_partition_count": optimal,
            "tie_break_seed": config["tie_break_seed"],
        }
        records.append(record)
        print(f"{group['test_id']}: train={counts['train']}, validation={counts['validation']}, "
              f"test={counts['test']}; feasible={feasible}, nearest={optimal}")
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "split_candidates.csv", FIELDS, records)
    write_csv(args.output / "label_support.csv", SUPPORT_FIELDS, label_records)
    report = build_report(records, len(rows), config, minimums)
    (args.output / "split_report.md").write_text(report, encoding="utf-8")
    print(f"Wrote {len(records)} partitions and {len(label_records)} label-support rows to {args.output}")


if __name__ == "__main__":
    main()
