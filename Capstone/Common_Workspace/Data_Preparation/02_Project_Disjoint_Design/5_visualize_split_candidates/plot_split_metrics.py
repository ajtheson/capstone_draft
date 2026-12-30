"""Plot text-distance indicators for fixed project-disjoint split candidates."""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter, MaxNLocator
from matplotlib.transforms import Bbox

ROOT = Path(__file__).resolve().parent
METRICS = {"oov_rate": (0, 1), "tfidf_cosine": (0, 1), "sbert_cosine": (-1, 1)}


def id_order(value):
    digits = "".join(re.findall(r"\d", value))
    return int(digits) if digits else -1, value


def read_metrics(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"test_id", "train_requirements", "validation_requirements", "test_requirements", *METRICS}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Metrics CSV is missing required columns.")
        records = list(reader)
    if not records:
        raise ValueError("Metrics CSV is empty.")
    rows, seen = [], set()
    dataset_size = None
    for record in records:
        if None in record or any(record.get(key) is None for key in required):
            raise ValueError("Malformed metrics CSV row.")
        name = record["test_id"].strip()
        if not name or name in seen:
            raise ValueError("Candidate identifiers must be nonempty and unique.")
        seen.add(name)
        row = {"test_id": name}
        for key, (low, high) in METRICS.items():
            try:
                value = float(record[key])
            except (TypeError, ValueError) as error:
                raise ValueError(f"Missing or invalid {key} for {name}.") from error
            if not math.isfinite(value) or not low <= value <= high:
                raise ValueError(f"Out-of-range {key} for {name}.")
            row[key] = value
        counts = [int(record[f"{split}_requirements"]) for split in ("train", "validation", "test")]
        if min(counts) < 1:
            raise ValueError("Requirement counts must be positive.")
        if dataset_size is None:
            dataset_size = sum(counts)
        if sum(counts) != dataset_size:
            raise ValueError("Candidates have different total dataset sizes.")
        row["test_ratio"] = counts[2] / sum(counts)
        rows.append(row)
    return sorted(rows, key=lambda row: id_order(row["test_id"]))


def style_axis(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color("#94A3B8")
    ax.tick_params(colors="#334155", labelsize=9)
    ax.set_axisbelow(True)


def local_limits(values, left=0.12, right=0.35):
    low, high = min(values), max(values)
    span = high - low
    if not span:
        span = max(abs(low) * 0.05, 0.02)
    return low - span * left, high + span * right


def save_overview(rows, path, dpi):
    fig, axes = plt.subplots(1, 3, figsize=(16.8, 9.6), sharey=True)
    panels = (
        ("oov_rate", 100, "OOV rate", "Higher = greater lexical novelty", "OOV (%)", lambda v: f"{v:.2f}%"),
        ("tfidf_cosine", 1, "TF-IDF cosine", "Lower = greater lexical difference", "Cosine similarity", lambda v: f"{v:.5f}"),
        ("sbert_cosine", 1, "SBERT cosine", "Lower = greater embedding difference", "Cosine similarity", lambda v: f"{v:.5f}"),
    )
    annotations = []
    for ax, (key, scale, title, subtitle, xlabel, formatter) in zip(axes, panels):
        values = [row[key] * scale for row in rows]
        ax.scatter(values, range(len(rows)), s=45, color="#2563EB", edgecolors="white", linewidths=0.7, zorder=3)
        low, high = local_limits(values)
        ax.set_xlim(low, high)
        ax.set_ylim(-0.7, len(rows) - 0.3)
        ax.set_title(title + "\n" + subtitle, fontsize=10.5, fontweight="bold", pad=14, linespacing=1.7)
        ax.set_xlabel(xlabel, fontsize=10, labelpad=10)
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.xaxis.set_major_formatter(FormatStrFormatter("%.2f" if key == "oov_rate" else "%.3f"))
        ax.grid(axis="y", color="#E2E8F0", linewidth=0.65)
        ax.grid(axis="x", color="#F1F5F9", linewidth=0.7)
        style_axis(ax)
        for position, value in enumerate(values):
            annotations.append((ax, ax.annotate(
                formatter(value), (value, position), xytext=(7, 0), textcoords="offset points",
                va="center", ha="left", fontsize=8.5, color="#334155",
            )))
    labels = [f"{row['test_id']}  ({row['test_ratio']:.1%})" for row in rows]
    axes[0].set_yticks(range(len(rows)), labels)
    axes[0].invert_yaxis()
    axes[0].set_ylabel("Candidate (test requirement share)", fontsize=10, labelpad=12)
    for ax in axes[1:]:
        ax.tick_params(axis="y", labelleft=False)
    fig.suptitle("Train–test text differences", fontsize=17, fontweight="bold", y=0.98)
    fig.text(0.5, 0.932, f"{len(rows)} fixed project-disjoint partitions · candidate ID order",
             ha="center", fontsize=10.5, color="#475569")
    fig.text(0.5, 0.023, "Panels use separate observed ranges with padding. Compare numeric values; distances across panels are not on a common scale.",
             ha="center", fontsize=9, color="#475569")
    fig.subplots_adjust(left=0.145, right=0.985, bottom=0.105, top=0.84, wspace=0.20)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax, text in annotations:
        box = text.get_window_extent(renderer)
        bounds = ax.get_window_extent(renderer)
        if box.x0 < bounds.x0 or box.x1 > bounds.x1 or box.y0 < bounds.y0 or box.y1 > bounds.y1:
            raise AssertionError("An overview value label falls outside its panel.")
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def place_candidate_labels(ax, rows, x, y):
    """Place equal-style labels using candidate ID order and measured bounds."""
    fig = ax.figure
    texts = [ax.text(
        a, b, row["test_id"], ha="center", va="center", fontsize=9, color="#1E293B",
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.92, "pad": 0.12}, zorder=4,
    ) for row, a, b in zip(rows, x, y)]
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    viewport = ax.get_window_extent(renderer).padded(-7)
    points = ax.transData.transform(list(zip(x, y)))
    occupied = []
    for text, point in zip(texts, points):
        box = text.get_bbox_patch().get_window_extent(renderer)
        half_w, half_h = box.width / 2, box.height / 2
        candidates = []
        for radius in (0, 12, 24, 40, 60, 85, 115, 150):
            dx, dy = half_w + 9 + radius, half_h + 10 + radius
            candidates.extend(((dx, 0), (-dx, 0), (0, dy), (0, -dy),
                               (dx, dy), (-dx, dy), (dx, -dy), (-dx, -dy)))
        choices = []
        for index, (dx, dy) in enumerate(candidates):
            cx, cy = point[0] + dx, point[1] + dy
            bounds = Bbox.from_extents(cx - half_w, cy - half_h, cx + half_w, cy + half_h)
            if not (viewport.contains(bounds.x0, bounds.y0) and viewport.contains(bounds.x1, bounds.y1)):
                continue
            if any(bounds.padded(3).overlaps(other) for other in occupied):
                continue
            if any(bounds.padded(7).contains(p[0], p[1]) for p in points):
                continue
            choices.append((dx * dx + dy * dy, index, bounds, (cx, cy)))
        if not choices:
            raise ValueError("Could not place all candidate labels without overlap.")
        _, _, bounds, center = min(choices, key=lambda choice: choice[:2])
        occupied.append(bounds)
        position = ax.transData.inverted().transform(center)
        text.set_position(position)
        ax.annotate("", xy=ax.transData.inverted().transform(point), xytext=position,
                    arrowprops={"arrowstyle": "-", "color": "#94A3B8", "linewidth": 0.65,
                                "shrinkA": 5, "shrinkB": 5}, zorder=2)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    actual = [text.get_bbox_patch().get_window_extent(renderer) for text in texts]
    for i, box in enumerate(actual):
        if any(box.overlaps(other) for other in actual[i + 1:]):
            raise AssertionError("Candidate labels overlap.")
        if any(box.padded(4).contains(point[0], point[1]) for point in points):
            raise AssertionError("A candidate label covers a data point.")


def save_tradeoff(rows, path, dpi):
    fig, ax = plt.subplots(figsize=(12.8, 8.8))
    x = [row["oov_rate"] * 100 for row in rows]
    y = [row["sbert_cosine"] for row in rows]
    color = [row["tfidf_cosine"] for row in rows]
    points = ax.scatter(x, y, c=color, cmap="viridis", s=100, edgecolors="#334155", linewidths=0.65, zorder=3)
    ax.set_xlim(*local_limits(x, 0.17, 0.17))
    ax.set_ylim(*local_limits(y, 0.17, 0.17))
    ax.set_xlabel("OOV rate (%) — higher means more unseen vocabulary", fontsize=10.5, labelpad=11)
    ax.set_ylabel("SBERT cosine — lower means greater embedding difference", fontsize=10.5, labelpad=11)
    ax.xaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.3f"))
    ax.xaxis.set_major_locator(MaxNLocator(7))
    ax.yaxis.set_major_locator(MaxNLocator(7))
    ax.grid(color="#E2E8F0", linewidth=0.7)
    style_axis(ax)
    colorbar = fig.colorbar(points, ax=ax, pad=0.035, fraction=0.045)
    colorbar.set_label("TF-IDF cosine — lower means greater lexical difference", fontsize=10, labelpad=11)
    colorbar.ax.yaxis.set_major_formatter(FormatStrFormatter("%.3f"))
    colorbar.ax.tick_params(labelsize=9)
    colorbar.outline.set_edgecolor("#94A3B8")
    fig.suptitle("Three text indicators for candidate partitions", fontsize=16, fontweight="bold", y=0.98)
    fig.text(0.5, 0.927, "Greater difference: right (OOV), down (SBERT), darker color (TF-IDF).",
             ha="center", fontsize=10, color="#475569")
    fig.text(0.5, 0.024, "One equal-size point per candidate. Axes and color bar show observed ranges; the indicators are not combined into a score.",
             ha="center", fontsize=9, color="#475569")
    fig.subplots_adjust(left=0.10, right=0.90, bottom=0.115, top=0.865)
    place_candidate_labels(ax, rows, x, y)
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "input" / "split_metrics.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "output")
    parser.add_argument("--dpi", type=int, default=300)
    args = parser.parse_args()
    if args.dpi < 72:
        parser.error("--dpi must be at least 72")
    rows = read_metrics(args.input)
    args.output.mkdir(parents=True, exist_ok=True)
    paths = (args.output / "text_distance_overview.png", args.output / "text_distance_tradeoff.png")
    save_overview(rows, paths[0], args.dpi)
    save_tradeoff(rows, paths[1], args.dpi)
    print(f"Plotted {len(rows)} candidates in ID order.")
    for path in paths:
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
