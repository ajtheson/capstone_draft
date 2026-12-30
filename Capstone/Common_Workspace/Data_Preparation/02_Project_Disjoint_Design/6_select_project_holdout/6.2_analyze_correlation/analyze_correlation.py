"""Describe correlations and population dispersion of normalized text scores."""

from __future__ import annotations

import argparse
import csv
import io
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
COLUMNS = ("oov_score", "tfidf_score", "sbert_score")


def id_order(value):
    digits = "".join(re.findall(r"\d", value))
    return int(digits) if digits else -1, value


def load_scores(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = ("test_id", *COLUMNS)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError("Missing candidate ID or normalized score columns.")
        rows = list(reader)
    if len(rows) < 2 or any(None in row or any(row.get(key) is None for key in required) for row in rows):
        raise ValueError("At least two well-formed candidate rows are required.")
    identifiers = [row["test_id"] for row in rows]
    if any(not name.strip() or name != name.strip() for name in identifiers) or len(set(identifiers)) != len(identifiers):
        raise ValueError("Candidate IDs must be nonempty, unique and without padding.")
    for row in rows:
        for column in COLUMNS:
            try:
                value = float(row[column])
            except (ValueError, TypeError) as error:
                raise ValueError(f"Invalid {column} for {row['test_id']}.") from error
            if not math.isfinite(value) or not 0 <= value <= 1:
                raise ValueError(f"Score outside [0, 1] for {row['test_id']}: {column}.")
            row[column] = value
    return sorted(rows, key=lambda row: id_order(row["test_id"]))


def indicator_statistics(records):
    """Compute descriptive Pearson correlations and population standard deviations."""
    if len(records) < 2:
        raise ValueError("At least two candidates are needed for correlation.")
    centered, squares, deviations = {}, {}, {}
    for column in COLUMNS:
        values = [float(row[column]) for row in records]
        if any(not math.isfinite(value) for value in values):
            raise ValueError(f"Nonfinite score in {column}.")
        mean = math.fsum(values) / len(values)
        centered[column] = [value - mean for value in values]
        squares[column] = math.fsum(value * value for value in centered[column])
        if not squares[column]:
            raise ValueError(f"Correlation is undefined for constant {column}.")
        deviations[column] = math.sqrt(squares[column] / len(values))
    correlation = {}
    for first in COLUMNS:
        correlation[first] = {}
        for second in COLUMNS:
            if first == second:
                value = 1.0
            else:
                numerator = math.fsum(a * b for a, b in zip(centered[first], centered[second]))
                value = numerator / math.sqrt(squares[first] * squares[second])
                if not -1 - 1e-12 <= value <= 1 + 1e-12:
                    raise ArithmeticError("Pearson correlation outside [-1, 1].")
                value = max(-1.0, min(1.0, value))
            correlation[first][second] = value
    return correlation, deviations


def build_report(records, correlation, deviations):
    lines = [
        "# Tương quan và độ phân tán của các chỉ số", "",
        f"- Số ứng viên: {len(records)}; dùng toàn bộ tập ứng viên trước lọc Pareto.",
        "- Biến phân tích: ba điểm chuẩn hóa, đã cùng chiều cao hơn = khác biệt lớn hơn.", "",
        "## Ma trận tương quan Pearson", "",
        "| Chỉ số | " + " | ".join(COLUMNS) + " |",
        "|---|" + "---:|" * len(COLUMNS),
    ]
    for column in COLUMNS:
        lines.append("| " + column + " | " + " | ".join(
            f"{correlation[column][other]:.6f}" for other in COLUMNS
        ) + " |")
    lines += [
        "", "## Độ lệch chuẩn", "",
        "| Chỉ số | Độ lệch chuẩn |", "|---|---:|",
    ]
    for column in COLUMNS:
        lines.append(f"| {column} | {deviations[column]:.6f} |")
    lines += [
        "", "Độ lệch chuẩn tính theo tổng thể (`ddof = 0`), chia phương sai cho số ứng viên. "
        "Bảng hiển thị sáu chữ số thập phân; phép tính dùng giá trị đầy đủ.", "",
    ]
    return "\n".join(lines)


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
    records = load_scores(ROOT / "input" / "normalized_metrics.csv")
    correlation, deviations = indicator_statistics(records)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_table(args.output_dir / "correlation_matrix.csv", ("indicator", *COLUMNS), [
        {"indicator": column, **correlation[column]} for column in COLUMNS
    ])
    write_table(args.output_dir / "standard_deviations.csv", ("indicator", "population_std"), [
        {"indicator": column, "population_std": deviations[column]} for column in COLUMNS
    ])
    write_bytes(args.output_dir / "correlation_summary.md", build_report(records, correlation, deviations).encode("utf-8"))
    print(f"Computed Pearson matrix and population standard deviations for {len(records)} candidates.")
    print(f"Output: {args.output_dir}")


if __name__ == "__main__":
    main()
