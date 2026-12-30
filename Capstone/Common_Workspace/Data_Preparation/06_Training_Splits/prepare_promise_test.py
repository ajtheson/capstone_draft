"""Export the preprocessed PROMISE dataset in the model's Excel format."""

from __future__ import annotations

import ast
from collections import Counter
import csv
import json

from split_datasets import FIELDS, ROOT, write_excel


def main():
    taxonomy = json.loads((ROOT / "input/taxonomy_reduced.json").read_text(encoding="utf-8-sig"))
    codes = {node["code"] for node in taxonomy["nodes"]}
    with (ROOT / "input/promise_processed.csv").open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(FIELDS):
            raise ValueError("PROMISE must have the same eight columns as the processed main dataset.")
        rows = list(reader)
    if not rows:
        raise ValueError("PROMISE is empty.")
    seen = set()
    support = Counter()
    for index, row in enumerate(rows, start=1):
        if None in row or any(row.get(field) is None for field in FIELDS):
            raise ValueError(f"Malformed PROMISE row {index}.")
        for field in ("req_id", "word_count_before", "word_count_after"):
            value = int(row[field])
            if str(value) != row[field] or value < 0:
                raise ValueError(f"Invalid {field} in PROMISE row {index}.")
            row[field] = value
        if row["req_id"] < 1 or row["req_id"] in seen:
            raise ValueError("PROMISE requirement IDs must be positive and unique.")
        seen.add(row["req_id"])
        if not all(row[field].strip() for field in ("project_id", "requirement_text", "processed_text")):
            raise ValueError(f"Missing project or text in PROMISE row {index}.")
        if row["word_count_before"] != len(row["requirement_text"].split()) or row["word_count_after"] != len(row["processed_text"].split()):
            raise ValueError(f"Word counts disagree in PROMISE row {index}.")
        labels = ast.literal_eval(row["valid_labels"])
        if not isinstance(labels, list) or not labels or any(not isinstance(code, str) or code not in codes for code in labels):
            raise ValueError(f"Invalid PROMISE labels in row {index}.")
        if set(labels) != set(row["label"].split(",")):
            raise ValueError(f"Label columns disagree in PROMISE row {index}.")
        positives = set()
        for code in labels:
            pieces = code.split(".")
            positives.update(".".join(pieces[:depth]) for depth in range(1, len(pieces) + 1))
        if not positives.issubset(codes):
            raise ValueError("PROMISE labels have ancestors missing from the taxonomy.")
        support.update(positives)
    destination = ROOT / "output/promise/test.xlsx"
    destination.parent.mkdir(parents=True, exist_ok=True)
    write_excel(destination, rows)
    print(f"PROMISE: {len(rows)} requirements; {len({row['project_id'] for row in rows})} projects.")
    for level in (1, 2, 3):
        expected = {code for code in codes if len(code.split('.')) == level}
        present = expected & support.keys()
        missing = sorted(expected - present)
        print(f"L{level} coverage: {len(present)}/{len(expected)}; missing: {', '.join(missing) or 'none'}.")
    print(f"Output: {destination}")


if __name__ == "__main__":
    main()
