"""Map PROMISE annotations to the fixed reduced taxonomy without changing texts."""

from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import csv
import io
import json
from pathlib import Path
import re

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
CODE = re.compile(r"[12](?:\.[1-9][0-9]*){0,2}\Z")


def code_order(code):
    return tuple(int(part) for part in code.split("."))


def ancestors(code):
    parts = code.split(".")
    return {".".join(parts[:depth]) for depth in range(1, len(parts) + 1)}


def load_taxonomy(path):
    taxonomy = json.loads(path.read_text(encoding="utf-8-sig"))
    nodes = {}
    for node in taxonomy["nodes"]:
        code = node["code"]
        if not isinstance(code, str) or not CODE.fullmatch(code) or code in nodes:
            raise ValueError("Invalid or repeated taxonomy code.")
        nodes[code] = node
    if not nodes:
        raise ValueError("The reduced taxonomy is empty.")
    for code, node in nodes.items():
        expected_parent = code.rpartition(".")[0] or None
        if not ancestors(code).issubset(nodes) or node["parent"] != expected_parent:
            raise ValueError(f"Invalid ancestry for {code}.")
        expected_terminal = not any(other.startswith(code + ".") for other in nodes)
        if node["terminal"] != expected_terminal or node["level"] != len(code.split(".")):
            raise ValueError(f"Inconsistent level or terminal flag for {code}.")
    mapping = taxonomy["removed_code_to_retained_ancestor"]
    for source, target in mapping.items():
        if not CODE.fullmatch(source) or source in nodes or target not in nodes or target not in ancestors(source) - {source}:
            raise ValueError(f"Invalid removed-code mapping: {source} -> {target}.")
    return nodes, mapping


def parse_labels(value, source_row):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing labels at source row {source_row}.")
    try:
        labels = ast.literal_eval(value)
    except (ValueError, SyntaxError) as error:
        raise ValueError(f"Expected a list of label strings at source row {source_row}.") from error
    if not isinstance(labels, list) or not labels or any(
        not isinstance(label, str) or not CODE.fullmatch(label) for label in labels
    ):
        raise ValueError(f"Invalid label list at source row {source_row}.")
    return set(labels)


def reduce_labels(labels, nodes, mapping):
    unknown = labels - (set(nodes) | set(mapping))
    if unknown:
        raise ValueError(f"Labels outside the fixed taxonomy and mapping: {sorted(unknown)}.")
    mapped = {mapping.get(label, label) for label in labels}
    # A recorded descendant already implies its ancestors; do not store both.
    endpoints = {label for label in mapped if not any(other.startswith(label + ".") for other in mapped)}
    return sorted(endpoints, key=code_order)


def project_id(value, source_row):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"Invalid project ID at source row {source_row}.")
    if isinstance(value, float):
        if not value.is_integer():
            raise ValueError(f"Noninteger project ID at source row {source_row}.")
        value = int(value)
    identifier = str(value)
    if not identifier.strip() or identifier != identifier.strip():
        raise ValueError(f"Invalid project ID at source row {source_row}.")
    return identifier


def read_and_map(path, nodes, mapping):
    dataset, trace = [], []
    support, project_support = Counter(), defaultdict(set)
    mapping_support, stopped_parents = Counter(), Counter()
    stopped_rows = 0
    workbook = load_workbook(path, read_only=True, data_only=False)
    try:
        if "data" not in workbook.sheetnames:
            raise ValueError("Expected source sheet 'data'.")
        rows = workbook["data"].iter_rows()
        header = next(rows, None)
        names = [cell.value for cell in header] if header else []
        required = ("project_id", "text", "labels")
        if any(names.count(name) != 1 for name in required):
            raise ValueError("Expected unique project_id, text and labels columns.")
        indices = [names.index(name) for name in required]
        for source_row, cells in enumerate(rows, start=2):
            if all(cell.value is None for cell in cells):
                continue
            selected = [cells[index] for index in indices]
            if any(cell.data_type == "f" for cell in selected):
                raise ValueError(f"Unexpected formula at source row {source_row}.")
            raw_project, text, raw_labels = [cell.value for cell in selected]
            identifier = project_id(raw_project, source_row)
            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"Missing requirement text at source row {source_row}.")
            labels = parse_labels(raw_labels, source_row)
            reduced = reduce_labels(labels, nodes, mapping)
            label_string = ",".join(reduced)
            dataset.append({"project_id": identifier, "requirement": text, "label": label_string})
            if labels != set(reduced):
                trace.append({
                    "source_row": source_row, "project_id": identifier,
                    "original_labels": raw_labels, "reduced_labels": label_string,
                })
            mapping_support.update(label for label in labels if label in mapping)
            closure = set().union(*(ancestors(label) for label in reduced))
            support.update(closure)
            for label in closure:
                project_support[label].add(identifier)
            nonterminal = [label for label in reduced if not nodes[label]["terminal"]]
            stopped_parents.update(nonterminal)
            stopped_rows += bool(nonterminal)
    finally:
        workbook.close()
    if not dataset:
        raise ValueError("The source dataset is empty.")
    return dataset, trace, support, project_support, mapping_support, stopped_parents, stopped_rows


def report(dataset, trace, nodes, mapping, support, mapping_support, stopped_parents, stopped_rows):
    missing = sorted(set(nodes) - set(support), key=code_order)
    lines = [
        "# Kết quả chuẩn bị PROMISE", "",
        f"- Số requirement: {len(dataset)}.",
        f"- Số dự án: {len({row['project_id'] for row in dataset})}.",
        f"- Số requirement thay đổi bộ nhãn: {len(trace)}.",
        f"- Độ phủ cây rút gọn: {len(nodes) - len(missing)}/{len(nodes)} nhãn.",
        "- Nhãn chưa xuất hiện: " + (", ".join(missing) if missing else "không có") + ".", "",
        "## Độ phủ theo tầng", "",
        "| Tầng | Số nhãn trong cây | Số nhãn xuất hiện |", "|---|---:|---:|",
    ]
    for level in (1, 2, 3):
        codes = {code for code, node in nodes.items() if node["level"] == level}
        lines.append(f"| L{level} | {len(codes)} | {len(codes & set(support))} |")
    lines += [
        "", "Độ phủ và số đếm theo nhãn bao gồm tổ tiên của các nhãn được ghi nhận.", "",
        "## Ánh xạ được sử dụng", "",
        "| Nhãn gốc | Nhãn sau ánh xạ | Số requirement có nhãn gốc |", "|---|---|---:|",
    ]
    for code in sorted(mapping_support, key=code_order):
        lines.append(f"| {code} | {mapping[code]} | {mapping_support[code]} |")
    lines += [
        "", "Một requirement có thể chứa nhiều nhãn được ánh xạ; không cộng bảng này để tính số câu thay đổi.",
        "", "## Nhãn dừng ở cha còn nhãn con", "",
        f"Số requirement có ít nhất một nhãn kết thúc ở cha còn nhãn con: {stopped_rows}.", "",
        "| Nhãn cha | Số requirement ghi nhận nhãn cha ở điểm dừng |", "|---|---:|",
    ]
    for code in sorted(stopped_parents, key=code_order):
        lines.append(f"| {code} | {stopped_parents[code]} |")
    if not stopped_parents:
        lines.append("| Không có | 0 |")
    return "\n".join(lines) + "\n"


def write_bytes(path, content):
    if not path.is_file() or path.read_bytes() != content:
        path.write_bytes(content)


def write_table(path, fields, records):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    write_bytes(path, buffer.getvalue().encode("utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    if args.output_dir.resolve().is_relative_to((ROOT / "input").resolve()):
        parser.error("Output must be outside input/")
    nodes, mapping = load_taxonomy(ROOT / "input" / "taxonomy_reduced.json")
    dataset, trace, support, projects, used, stopped, stopped_rows = read_and_map(
        ROOT / "input" / "PROMISE_exp.xlsx", nodes, mapping
    )
    content = report(dataset, trace, nodes, mapping, support, used, stopped, stopped_rows)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_table(args.output_dir / "promise_reduced.csv", ("project_id", "requirement", "label"), dataset)
    write_table(args.output_dir / "label_mapping_trace.csv", ("source_row", "project_id", "original_labels", "reduced_labels"), trace)
    write_table(args.output_dir / "label_coverage.csv", ("code", "level", "requirements", "projects"), [
        {"code": code, "level": nodes[code]["level"], "requirements": support[code], "projects": len(projects[code])}
        for code in sorted(nodes, key=code_order)
    ])
    write_bytes(args.output_dir / "preparation_report.md", content.encode("utf-8"))
    print(f"Requirements: {len(dataset)}; projects: {len({row['project_id'] for row in dataset})}")
    print(f"Changed label sets: {len(trace)}; covered taxonomy codes: {len(set(support) & set(nodes))}/{len(nodes)}")
    print(f"Output: {args.output_dir}")


if __name__ == "__main__":
    main()
