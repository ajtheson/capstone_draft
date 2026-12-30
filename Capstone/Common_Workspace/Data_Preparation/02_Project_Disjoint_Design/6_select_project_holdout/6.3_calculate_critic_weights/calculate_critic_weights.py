"""Calculate CRITIC weights from full-precision correlations and deviations."""

from __future__ import annotations

import argparse
import csv
import io
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INDICATORS = ("oov_score", "tfidf_score", "sbert_score")
FIELDS = ("indicator", "population_std", "conflict_sum", "information_content", "weight")


def read_indicators(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = ("indicator", *fields)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError(f"Missing required columns in {path.name}.")
        rows = list(reader)
    if any(None in row or any(row.get(key) is None for key in required) for row in rows):
        raise ValueError(f"Malformed input: {path.name}.")
    names = [row["indicator"] for row in rows]
    if len(names) != len(INDICATORS) or set(names) != set(INDICATORS):
        raise ValueError(f"Expected exactly one row per indicator in {path.name}.")
    result = {}
    for row in rows:
        values = {}
        for field in fields:
            try:
                value = float(row[field])
            except (ValueError, TypeError) as error:
                raise ValueError(f"Invalid {field} for {row['indicator']} in {path.name}.") from error
            if not math.isfinite(value):
                raise ValueError(f"Nonfinite {field} for {row['indicator']} in {path.name}.")
            values[field] = value
        result[row["indicator"]] = values
    return result


def load_statistics():
    correlation = read_indicators(ROOT / "input" / "correlation_matrix.csv", INDICATORS)
    rows = read_indicators(ROOT / "input" / "standard_deviations.csv", ("population_std",))
    deviations = {name: rows[name]["population_std"] for name in INDICATORS}
    for name in INDICATORS:
        if deviations[name] <= 0:
            raise ValueError(f"A positive population standard deviation is required for {name}.")
        if correlation[name][name] != 1.0:
            raise ValueError(f"Self-correlation must be 1 for {name}.")
        for other in INDICATORS:
            value = correlation[name][other]
            if not -1 <= value <= 1:
                raise ValueError("Pearson correlation must be in [-1, 1].")
            if not math.isclose(value, correlation[other][name], rel_tol=0, abs_tol=1e-12):
                raise ValueError("The correlation matrix must be symmetric.")
    return correlation, deviations


def critic_weights(correlation, deviations):
    """Apply C_j = sigma_j * sum_k(1-r_jk), then normalize C_j."""
    records = []
    for name in INDICATORS:
        conflict = math.fsum(1.0 - correlation[name][other] for other in INDICATORS)
        information = deviations[name] * conflict
        if not math.isfinite(information) or information < 0:
            raise ArithmeticError("CRITIC information content must be finite and nonnegative.")
        records.append({
            "indicator": name,
            "population_std": deviations[name],
            "conflict_sum": conflict,
            "information_content": information,
        })
    total = math.fsum(row["information_content"] for row in records)
    if not math.isfinite(total) or total <= 0:
        raise ValueError("CRITIC weights require positive, finite total information content.")
    for row in records:
        row["weight"] = row["information_content"] / total
    return records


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
    parser.add_argument("--output", type=Path, default=ROOT / "output" / "critic_weights.csv")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".csv":
        parser.error("--output must be a .csv file")
    if args.output.resolve().is_relative_to((ROOT / "input").resolve()):
        parser.error("Output must be outside input/")
    correlation, deviations = load_statistics()
    records = critic_weights(correlation, deviations)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_table(args.output, records)
    for row in records:
        print(f"{row['indicator']}: {row['weight']:.6f}")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
