"""Rank Pareto candidates using CRITIC and equal-weight additive scores."""

from __future__ import annotations

import argparse
import csv
import io
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SCORES = ("oov_score", "tfidf_score", "sbert_score")
BASE_FIELDS = ("test_id", "oov_rate", "tfidf_cosine", "sbert_cosine", *SCORES)
CONTRIBUTIONS = ("critic_oov_contribution", "critic_tfidf_contribution", "critic_sbert_contribution")
FIELDS = (*BASE_FIELDS, *CONTRIBUTIONS, "critic_score", "critic_rank", "equal_score", "equal_rank")
SUMMARY_FIELDS = ("test_id", "critic_score", "critic_rank", "equal_rank")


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
    return rows


def finite_number(value, description):
    try:
        number = float(value)
    except (ValueError, TypeError) as error:
        raise ValueError(f"Invalid number: {description}.") from error
    if not math.isfinite(number):
        raise ValueError(f"Nonfinite number: {description}.")
    return number


def load_inputs():
    rows = read_rows(ROOT / "input" / "pareto_candidates.csv", BASE_FIELDS)
    identifiers = [row["test_id"] for row in rows]
    if any(not name.strip() or name != name.strip() for name in identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError("Candidate IDs must be nonempty, unique and without padding.")
    ranges = {
        "oov_rate": (0, 1), "tfidf_cosine": (0, 1), "sbert_cosine": (-1, 1),
        **{score: (0, 1) for score in SCORES},
    }
    for row in rows:
        for column, (low, high) in ranges.items():
            number = finite_number(row[column], f"{column} for {row['test_id']}")
            if not low <= number <= high:
                raise ValueError(f"Out-of-range {column} for {row['test_id']}.")
    weight_rows = read_rows(ROOT / "input" / "critic_weights.csv", ("indicator", "weight"))
    names = [row["indicator"] for row in weight_rows]
    if len(names) != len(SCORES) or set(names) != set(SCORES):
        raise ValueError("Expected exactly one weight for each of the three normalized scores.")
    weights = {row["indicator"]: finite_number(row["weight"], row["indicator"]) for row in weight_rows}
    if any(not 0 <= weight <= 1 for weight in weights.values()):
        raise ValueError("Weights must be in [0, 1].")
    if not math.isclose(math.fsum(weights.values()), 1, rel_tol=0, abs_tol=1e-12):
        raise ValueError("Weights must sum to 1; use full-precision CRITIC output.")
    return [{key: row[key] for key in BASE_FIELDS} for row in rows], weights


def assign_ranks(records, score_field, rank_field):
    """Use competition ranks: equal full-precision scores share rank (1, 1, 3)."""
    ordered = sorted(records, key=lambda row: (-row[score_field], id_order(row["test_id"])))
    previous, rank = None, 0
    for position, row in enumerate(ordered, start=1):
        if previous is None or row[score_field] != previous:
            rank = position
        row[rank_field] = rank
        previous = row[score_field]


def rank_candidates(records, weights):
    output = []
    for record in records:
        row = {key: record[key] for key in BASE_FIELDS}
        values = [float(row[score]) for score in SCORES]
        contributions = [value * weights[score] for score, value in zip(SCORES, values)]
        row.update(zip(CONTRIBUTIONS, contributions))
        row["critic_score"] = math.fsum(contributions)
        row["equal_score"] = math.fsum(values) / len(SCORES)
        output.append(row)
    assign_ranks(output, "critic_score", "critic_rank")
    assign_ranks(output, "equal_score", "equal_rank")
    return sorted(output, key=lambda row: (-row["critic_score"], id_order(row["test_id"])))


def write_table(path, records, fields=FIELDS):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    content = buffer.getvalue().encode("utf-8-sig")
    if not path.is_file() or path.read_bytes() != content:
        path.write_bytes(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output" / "candidate_ranking.csv")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".csv":
        parser.error("--output must be a .csv file")
    if args.output.resolve().is_relative_to((ROOT / "input").resolve()):
        parser.error("Output must be outside input/")
    summary_path = args.output.parent / "ranking_summary.csv"
    if args.output.resolve() == summary_path.resolve():
        parser.error("The detailed output and ranking_summary.csv must have different paths")
    records, weights = load_inputs()
    ranked = rank_candidates(records, weights)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_table(args.output, ranked)
    summary = [{key: row[key] for key in SUMMARY_FIELDS} for row in ranked]
    write_table(summary_path, summary, SUMMARY_FIELDS)
    print(f"Ranked {len(ranked)} candidates using CRITIC and equal weights.")
    for row in ranked:
        print(f"{row['test_id']}: CRITIC={row['critic_score']:.6f} (rank {row['critic_rank']}), "
              f"equal={row['equal_score']:.6f} (rank {row['equal_rank']})")
    print(f"Output: {args.output}")
    print(f"Summary: {summary_path}")


if __name__ == "__main__":
    main()
