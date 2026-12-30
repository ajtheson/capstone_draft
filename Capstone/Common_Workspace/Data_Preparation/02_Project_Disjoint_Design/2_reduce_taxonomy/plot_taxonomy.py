"""Draw the experiment taxonomy directly from its canonical JSON nodes."""

from __future__ import annotations

import argparse
import json
import textwrap
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
COLORS = (
    "#E4F0FA", "#E5F3EF", "#FFF0D9", "#F2EAF7", "#FBE8E7", "#E8EFF8",
    "#EAF4DF", "#FCEBCF", "#E1EFF1", "#F2E5F1", "#EEEAD9", "#E7EDF7",
)


def code_order(code):
    return tuple(int(part) for part in code.split("."))


def read_tree(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    records = data["nodes"]
    nodes = {node["code"]: node for node in records}
    if not nodes or len(nodes) != len(records):
        raise ValueError("Taxonomy nodes must be nonempty and have unique codes.")
    children = {code: [] for code in nodes}
    children["root"] = []
    for code, node in nodes.items():
        level = len(code.split("."))
        expected_parent = code.rsplit(".", 1)[0] if level > 1 else None
        if node["level"] != level or not 1 <= level <= 3 or node["parent"] != expected_parent:
            raise ValueError(f"Inconsistent level or parent: {code}")
        parent = node["parent"] or "root"
        if parent not in children:
            raise ValueError(f"Missing parent: {code}")
        children[parent].append(code)
    for code in children:
        children[code].sort(key=code_order)
    for code, node in nodes.items():
        if node["terminal"] != (not children[code]):
            raise ValueError(f"Inconsistent terminal status: {code}")
    return nodes, children


def draw_taxonomy(input_path, output_path):
    nodes, children = read_tree(input_path)
    positions = {}
    cursor = 0.0

    def place(code):
        nonlocal cursor
        if not children[code]:
            positions[code] = cursor
            cursor += 1.0
        else:
            for child in children[code]:
                place(child)
            positions[code] = (positions[children[code][0]] + positions[children[code][-1]]) / 2
        if code != "root" and nodes[code]["level"] == 2:
            cursor += 0.36
        if code != "root" and nodes[code]["level"] == 1:
            cursor += 0.65

    place("root")
    branch_colors = {"root": "#F0F2F5"}

    def paint(code, color):
        branch_colors[code] = color
        for child in children[code]:
            paint(child, color)

    color_index = 0
    for top in children["root"]:
        branch_colors[top] = "#E5ECF5"
        for branch in children[top]:
            paint(branch, COLORS[color_index % len(COLORS)])
            color_index += 1

    x = {0: 0.0, 1: 3.2, 2: 7.6, 3: 13.2}
    widths = {0: 2.0, 1: 2.7, 2: 4.4, 3: 5.4}
    wrap_width = {0: 18, 1: 21, 2: 34, 3: 41}
    fig, ax = plt.subplots(figsize=(17.5, max(12.0, cursor * 0.48)))
    boxes = {}
    for code in ["root", *sorted(nodes, key=code_order)]:
        level = 0 if code == "root" else nodes[code]["level"]
        if code == "root":
            label = "Requirements"
        else:
            label = code + "\n" + "\n".join(textwrap.wrap(
                nodes[code]["name"], width=wrap_width[level], break_long_words=False,
            ))
            if level == 2 and nodes[code]["terminal"]:
                label += "\n(terminal at L2)"
        line_height = 0.34 if level < 2 else 0.28
        height = 0.28 + line_height * len(label.splitlines())
        center_x, center_y = x[level], -positions[code]
        width = widths[level]
        boxes[code] = (center_x, center_y, width, height)
        ax.add_patch(FancyBboxPatch(
            (center_x - width / 2, center_y - height / 2), width, height,
            boxstyle="round,pad=0.08,rounding_size=0.06",
            linewidth=1.1, edgecolor="#475569", facecolor=branch_colors[code], zorder=2,
        ))
        ax.text(center_x, center_y, label, ha="center", va="center",
                fontsize=9.0 if level > 1 else 10.0,
                fontweight="bold" if level < 3 else "normal",
                color="#172033", linespacing=1.2, zorder=3)

    for parent, kids in children.items():
        if not kids:
            continue
        parent_x, parent_y, parent_w, _ = boxes[parent]
        start = parent_x + parent_w / 2 + 0.08
        ends = [boxes[c][0] - boxes[c][2] / 2 - 0.08 for c in kids]
        elbow = (start + min(ends)) / 2
        ys = [boxes[c][1] for c in kids]
        ax.plot([start, elbow], [parent_y, parent_y], color="#64748B", linewidth=0.9, zorder=1)
        ax.plot([elbow, elbow], [min(ys), max(ys)], color="#64748B", linewidth=0.9, zorder=1)
        for child, end in zip(kids, ends):
            child_y = boxes[child][1]
            ax.plot([elbow, end], [child_y, child_y], color="#64748B", linewidth=0.9, zorder=1)

    counts = Counter(n["level"] for n in nodes.values())
    terminal_l2 = [c for c in sorted(nodes, key=code_order) if nodes[c]["level"] == 2 and nodes[c]["terminal"]]
    for level in range(1, 4):
        ax.text(x[level], 1.1, f"L{level}", ha="center", va="bottom", fontsize=12,
                fontweight="bold", color="#334155")
    ax.set_xlim(-1.35, x[3] + widths[3] / 2 + 0.35)
    ax.set_ylim(-max(positions.values()) - 0.85, 1.65)
    ax.axis("off")
    fig.suptitle("Hierarchical FR/NFR taxonomy", fontsize=17, fontweight="bold", y=0.99)
    detail = f"{len(nodes)} labels: {counts[1]} at L1, {counts[2]} at L2, {counts[3]} at L3"
    if terminal_l2:
        detail += "  |  Terminal L2 branches: " + ", ".join(terminal_l2)
    fig.text(0.5, 0.965, detail, ha="center", fontsize=10, color="#475569")
    fig.subplots_adjust(left=0.02, right=0.99, bottom=0.015, top=0.94)
    # Check rendered box boundaries and text extents, not just label counts.
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for text in ax.texts:
        code = next((c for c in boxes if text.get_position() == boxes[c][:2]), None)
        if code is None:
            continue
        cx, cy, width, height = boxes[code]
        extent = text.get_window_extent(renderer=renderer).transformed(ax.transData.inverted())
        if extent.x0 < cx - width / 2 or extent.x1 > cx + width / 2 or extent.y0 < cy - height / 2 or extent.y1 > cy + height / 2:
            raise AssertionError(f"Text exceeds its node box: {code}; "
                                 f"text={extent.width:.3f}x{extent.height:.3f}, box={width:.3f}x{height:.3f}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Rendered {len(nodes)} labels ({counts[1]} L1, {counts[2]} L2, {counts[3]} L3).")
    print(f"Wrote {output_path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "output" / "taxonomy_reduced.json")
    parser.add_argument("--output", type=Path, default=HERE / "output" / "taxonomy_tree.png")
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve() or args.output.suffix.lower() != ".png":
        raise ValueError("Output must be a PNG file separate from the taxonomy JSON.")
    draw_taxonomy(args.input, args.output)


if __name__ == "__main__":
    main()
