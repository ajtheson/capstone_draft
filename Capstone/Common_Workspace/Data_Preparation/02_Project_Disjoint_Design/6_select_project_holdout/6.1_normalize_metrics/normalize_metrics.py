"""Normalize text indicators across the complete candidate population."""

from __future__ import annotations

import argparse
import csv
import io
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
METRICS = (
    ("oov_rate", "oov_score", 0, 1, False),
    ("tfidf_cosine", "tfidf_score", 0, 1, True),
    ("sbert_cosine", "sbert_score", -1, 1, True),
)
FIELDS = ("test_id", "oov_rate", "tfidf_cosine", "sbert_cosine", "oov_score", "tfidf_score", "sbert_score")


def id_order(value):
    digits = "".join(re.findall(r"\d", value))
    return int(digits) if digits else -1, value


def read_rows(path, required):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError(f"Missing required columns in {path.name}.")
        rows = list(reader)
    if not rows or any(None in row or any(row.get(key) is None for key in required) for row in rows):
        raise ValueError(f"Empty or malformed input: {path.name}.")
    identifiers = [row["test_id"] for row in rows]
    if any(not name.strip() or name != name.strip() for name in identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError(f"Candidate IDs must be nonempty, unique and without padding in {path.name}.")
    return rows


def load_metrics():
    identity = ("train_projects", "validation_projects", "test_projects",
                "train_requirements", "validation_requirements", "test_requirements")
    rows = read_rows(ROOT / "input" / "split_metrics.csv", ("test_id", *identity, *(m[0] for m in METRICS)))
    candidates = read_rows(ROOT / "input" / "split_candidates.csv", ("test_id", *identity))
    source = {row["test_id"]: row for row in candidates}
    if {row["test_id"] for row in rows} != set(source):
        raise ValueError("Metric rows and split candidates have different identifiers.")
    for row in rows:
        if any(row[key] != source[row["test_id"]][key] for key in identity):
            raise ValueError(f"Metric row does not match the fixed partition: {row['test_id']}.")
    return sorted(rows, key=lambda row: id_order(row["test_id"]))


def normalize(rows):
    """Keep raw values and map each metric to an aligned score in [0, 1]."""
    if not rows:
        raise ValueError("The candidate population is empty.")
    result = [{key: row[key] for key in FIELDS[:4]} for row in rows]
    bounds = {}
    for raw, score, low, high, reverse in METRICS:
        values = []
        for row in rows:
            try:
                value = float(row[raw])
            except (ValueError, TypeError) as error:
                raise ValueError(f"Invalid {raw} for {row['test_id']}.") from error
            if not math.isfinite(value) or not low <= value <= high:
                raise ValueError(f"Out-of-range {raw} for {row['test_id']}.")
            values.append(value)
        minimum, maximum = min(values), max(values)
        if maximum == minimum:
            raise ValueError(f"{raw} has no variation; its normalization needs an explicit decision.")
        bounds[raw] = (minimum, maximum)
        for row, value in zip(result, values):
            row[score] = ((maximum - value) if reverse else (value - minimum)) / (maximum - minimum)
    return result, bounds


def write_table(path, records):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    content = buffer.getvalue().encode("utf-8-sig")
    if not path.is_file() or path.read_bytes() != content:
        path.write_bytes(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output" / "normalized_metrics.csv")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".csv":
        parser.error("--output must be a .csv file")
    if args.output.resolve().is_relative_to((ROOT / "input").resolve()):
        parser.error("Output must be outside input/")
    rows = load_metrics()
    records, bounds = normalize(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_table(args.output, records)
    for metric, (low, high) in bounds.items():
        print(f"{metric}: min={low:.10f}, max={high:.10f}")
    print(f"Normalized {len(records)} candidates")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
