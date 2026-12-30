"""Keep candidates not dominated on the three aligned normalized text scores."""

from __future__ import annotations

import argparse
import csv
import io
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
FIELDS = ("test_id", "oov_rate", "tfidf_cosine", "sbert_cosine", "oov_score", "tfidf_score", "sbert_score")
SCORES = ("oov_score", "tfidf_score", "sbert_score")
SCREENING_FIELDS = (*FIELDS, "is_pareto", "dominated_by")


def id_order(value):
    digits = "".join(re.findall(r"\d", value))
    return int(digits) if digits else -1, value


def load_scores(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS).issubset(reader.fieldnames or []):
            raise ValueError("Missing candidate ID, raw metric or normalized score columns.")
        rows = list(reader)
    if not rows or any(None in row or any(row.get(key) is None for key in FIELDS) for row in rows):
        raise ValueError("Expected nonempty, well-formed candidate rows.")
    identifiers = [row["test_id"] for row in rows]
    if any(not name.strip() or name != name.strip() for name in identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError("Candidate IDs must be nonempty, unique and without padding.")
    ranges = {
        "oov_rate": (0, 1), "tfidf_cosine": (0, 1), "sbert_cosine": (-1, 1),
        **{score: (0, 1) for score in SCORES},
    }
    for row in rows:
        for column, (low, high) in ranges.items():
            try:
                value = float(row[column])
            except (ValueError, TypeError) as error:
                raise ValueError(f"Invalid {column} for {row['test_id']}.") from error
            if not math.isfinite(value) or not low <= value <= high:
                raise ValueError(f"Out-of-range {column} for {row['test_id']}.")
    return sorted(({key: row[key] for key in FIELDS} for row in rows), key=lambda row: id_order(row["test_id"]))


def screen_pareto(records):
    """Retain ties and record every direct dominator, using unrounded scores."""
    scores = {row["test_id"]: tuple(float(row[column]) for column in SCORES) for row in records}
    output = []
    for row in sorted(records, key=lambda record: id_order(record["test_id"])):
        current = scores[row["test_id"]]
        dominators = []
        for other_id, other in scores.items():
            if other_id == row["test_id"]:
                continue
            if all(a >= b for a, b in zip(other, current)) and any(a > b for a, b in zip(other, current)):
                dominators.append(other_id)
        dominators.sort(key=id_order)
        output.append({
            **row, "is_pareto": "false" if dominators else "true",
            "dominated_by": ",".join(dominators),
        })
    return output


def write_table(path, fields, records):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    content = buffer.getvalue().encode("utf-8-sig")
    if not path.is_file() or path.read_bytes() != content:
        path.write_bytes(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    if args.output_dir.resolve().is_relative_to((ROOT / "input").resolve()):
        parser.error("Output must be outside input/")
    records = load_scores(ROOT / "input" / "normalized_metrics.csv")
    screening = screen_pareto(records)
    kept = [{key: row[key] for key in FIELDS} for row in screening if row["is_pareto"] == "true"]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_table(args.output_dir / "pareto_screening.csv", SCREENING_FIELDS, screening)
    write_table(args.output_dir / "pareto_candidates.csv", FIELDS, kept)
    print(f"Screened {len(records)} candidates; retained {len(kept)}: {', '.join(row['test_id'] for row in kept)}")
    print(f"Output: {args.output_dir}")


if __name__ == "__main__":
    main()
