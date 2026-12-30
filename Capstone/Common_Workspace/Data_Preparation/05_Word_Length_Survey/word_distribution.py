"""Survey raw/processed word counts with and without IQR filtering.

Adapted from the original model's data/3_preprocessing/word_distribution.py.
IQR filtering affects descriptive views only, never the source dataset.
"""
from __future__ import annotations

from pathlib import Path
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import pandas as pd

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "input/main_processed.csv"
OUTPUT = ROOT / "output"
COLUMNS = ("word_count_before", "word_count_after")
NAMES = {"word_count_before": "Before preprocessing", "word_count_after": "After preprocessing"}


def iqr_bounds(series):
    """Use linear-interpolated sample quartiles, as in the source script."""
    q1 = float(series.quantile(0.25, interpolation="linear"))
    q3 = float(series.quantile(0.75, interpolation="linear"))
    spread = q3 - q1
    return q1 - 1.5 * spread, q3 + 1.5 * spread


def remove_outliers(series):
    """Preserve the original inclusive 1.5 * IQR filtering rule."""
    lower, upper = iqr_bounds(series)
    return series[(series >= lower) & (series <= upper)]


def save_distribution(series, col_name):
    """Count exact lengths; percentages use the current view's retained N."""
    counts = series.value_counts().sort_index()
    distribution = pd.DataFrame({"count": counts, "percentage": counts / counts.sum() * 100})
    distribution["cumulative_percentage"] = distribution["percentage"].cumsum()
    distribution.index.name = col_name
    return distribution


def load_input(path):
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    required = {"req_id", "project_id", "requirement_text", "processed_text", *COLUMNS}
    if frame.empty or not required.issubset(frame.columns):
        raise ValueError("The input must contain processed requirements and both word-count columns.")
    if frame["req_id"].duplicated().any() or frame["req_id"].eq("").any():
        raise ValueError("Requirement IDs must be nonempty and unique.")
    if frame["project_id"].eq("").any():
        raise ValueError("Project IDs must be nonempty.")
    for column, text_column in zip(COLUMNS, ("requirement_text", "processed_text")):
        numbers = pd.to_numeric(frame[column], errors="raise")
        if not all(math.isfinite(value) and value >= 1 and value == int(value) for value in numbers):
            raise ValueError(f"{column} must contain positive integer word counts.")
        frame[column] = numbers.astype(int)
        if not frame[column].equals(frame[text_column].str.split().str.len()):
            raise ValueError(f"{column} does not match whitespace-delimited words in {text_column}.")
    return frame


def plot_bar_distribution(axis, distribution, title, show_values):
    """Retain exact-length bars and the source script's filtered count labels."""
    bars = axis.bar(distribution.index, distribution["count"], color="#3978A8", width=0.85)
    if show_values:
        for bar in bars:
            axis.annotate(str(int(bar.get_height())), (bar.get_x() + bar.get_width()/2, bar.get_height()),
                          xytext=(0, 3), textcoords="offset points", ha="center", fontsize=7)
    axis.set_title(title, fontsize=11, pad=10)
    axis.set_xlabel("Words per requirement")
    axis.set_ylabel("Number of requirements")
    axis.xaxis.set_major_locator(MaxNLocator(nbins=12, integer=True))
    axis.yaxis.set_major_locator(MaxNLocator(integer=True))
    axis.set_axisbelow(True)
    axis.grid(axis="y", color="#DCE3E8", linewidth=0.6)
    axis.spines[["top", "right"]].set_visible(False)


def plot_views(views, destination):
    figure, axes = plt.subplots(2, 2, figsize=(15, 10), layout="constrained")
    maximum_count = max(view["distribution"]["count"].max() for view in views)
    for row, filter_name in enumerate(("all", "iqr_inliers")):
        current = [view for view in views if view["filter"] == filter_name]
        # Match axes within each raw/processed pair for a fair visual comparison.
        lower = min(view["values"].min() for view in current)
        upper = max(view["values"].max() for view in current)
        for column, view in enumerate(current):
            title = f"{NAMES[view['column']]}\n{'All requirements' if row == 0 else 'IQR inliers'} | N = {len(view['values']):,}"
            axis = axes[row, column]
            plot_bar_distribution(axis, view["distribution"], title, show_values=row == 1)
            axis.set_xlim(lower - 1, upper + 1)
            axis.set_ylim(0, maximum_count * 1.14)
    figure.savefig(destination, dpi=180, facecolor="white", metadata={"Software": "Matplotlib"})
    plt.close(figure)


def format_number(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def build_report(frame, views):
    lines = ["# Khảo sát phân bố độ dài requirement", "",
             f"- Input: `input/{INPUT.name}`.",
             f"- Dataset: {len(frame):,} requirement, {frame['project_id'].nunique()} dự án.", "",
             "## Thống kê độ dài", "",
             "| Văn bản | Phạm vi | Số câu | Min | Q1 | Median | Q3 | Max | Độ dài phổ biến nhất |",
             "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for view in views:
        values = view["values"]
        label = "Trước tiền xử lý" if view["column"] == COLUMNS[0] else "Sau tiền xử lý"
        scope = "Toàn bộ" if view["filter"] == "all" else "Trong ngưỡng IQR"
        stats = [len(values), values.min(), values.quantile(.25), values.median(), values.quantile(.75), values.max()]
        lines.append(f"| {label} | {scope} | " + " | ".join(format_number(value) for value in stats)
                     + " | " + ", ".join(str(value) for value in values.mode()) + " |")
    lines += ["", "## Ngưỡng lọc IQR", "",
              "| Văn bản | Cận dưới | Cận trên | Câu ngoài ngưỡng | Tỷ lệ ngoài ngưỡng |",
              "|---|---:|---:|---:|---:|"]
    for column in COLUMNS:
        lower, upper = iqr_bounds(frame[column])
        removed = len(frame) - len(remove_outliers(frame[column]))
        label = "Trước tiền xử lý" if column == COLUMNS[0] else "Sau tiền xử lý"
        lines.append(f"| {label} | {format_number(lower)} | {format_number(upper)} | {removed} | {removed/len(frame):.2%} |")
    lines += ["", "IQR được tính riêng cho độ dài trước và sau tiền xử lý. Mỗi bảng hoặc biểu đồ lọc dùng các câu nằm trong ngưỡng tương ứng; hai tập câu này có thể khác nhau. Dataset nguồn vẫn giữ toàn bộ câu.",
              "", "## Tần suất sau tiền xử lý theo khoảng 5 từ", "",
              "| Số từ | Số câu | Tỷ lệ toàn dataset |", "|---|---:|---:|"]
    values = frame["word_count_after"]
    for lower in range(1, int(values.max()) + 1, 5):
        upper = lower + 4
        count = int(values.between(lower, upper).sum())
        lines.append(f"| {lower}–{upper} | {count} | {count/len(frame):.2%} |")
    return "\n".join(lines) + "\n"


def main():
    frame = load_input(INPUT)
    views = []
    for filter_name in ("all", "iqr_inliers"):
        for column in COLUMNS:
            values = frame[column] if filter_name == "all" else remove_outliers(frame[column])
            views.append({"column": column, "filter": filter_name, "values": values,
                          "distribution": save_distribution(values, "word_count")})
    OUTPUT.mkdir(parents=True, exist_ok=True)
    tables = []
    for view in views:
        table = view["distribution"].reset_index()
        table.insert(0, "word_count_column", view["column"])
        table.insert(1, "view", view["filter"])
        tables.append(table)
    pd.concat(tables, ignore_index=True).to_csv(OUTPUT / "word_count_distribution.csv", index=False,
                                               encoding="utf-8-sig", float_format="%.10f", lineterminator="\n")
    plot_views(views, OUTPUT / "word_count_distribution.png")
    (OUTPUT / "survey_report.md").write_text(build_report(frame, views), encoding="utf-8")
    print(f"Surveyed {len(frame)} requirements from {frame['project_id'].nunique()} projects.")
    for column in COLUMNS:
        lower, upper = iqr_bounds(frame[column])
        print(f"{column}: mode={frame[column].mode().tolist()}; median={frame[column].median():g}; IQR bounds=[{lower:g}, {upper:g}]; inliers={len(remove_outliers(frame[column]))}.")
    print(f"Output: {OUTPUT}")


if __name__ == "__main__":
    main()
