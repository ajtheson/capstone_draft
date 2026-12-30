"""Measure configured taxonomy proposals without choosing between them."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from taxonomy_support import inspect_scenario, load_inputs

ROOT = Path(__file__).resolve().parent
FIELDS = (
    "scenario", "test_id", "test_projects", "test_requirements", "test_ratio",
    "joint_status", "proof_train_projects", "proof_validation_projects",
    "proof_train_requirements", "proof_validation_requirements", "search_nodes",
)


def build_report(rows, taxonomy, constraints, summaries, terminal_merges):
    minimums = constraints["minimum_label_support"]
    lines = [
        "# Khảo sát các phương án rút gọn taxonomy", "",
        f"- Dữ liệu: {len(rows):,} requirement, {len({r['project_id'] for r in rows})} dự án.",
        f"- Taxonomy nguồn: {len(taxonomy)} mã.",
        f"- Hỗ trợ nhãn: train ≥ {minimums['train']}, validation ≥ {minimums['validation']}, "
        f"test ≥ {minimums['test']} requirement; giữ nguyên dự án.", "",
        "## Kết quả kiểm tra đồng thời", "",
        "Các phương án dùng mapping chung và mapping riêng trong `taxonomy_proposals.json`. "
        "Các mã không có mẫu không tham gia ràng buộc hỗ trợ của khảo sát.", "",
        "| Phương án | L1 | L2 | L3 | Câu đổi nhãn | Nhóm test đạt quy mô | "
        "Qua kiểm tra riêng từng mã | Khả thi đồng thời | Vô nghiệm | Chưa xác định | Test 3 dự án khả thi | Test 4 dự án khả thi |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in summaries:
        levels = s["levels"]
        lines.append(
            f"| {s['scenario']} | {levels.get(1, 0)} | {levels.get(2, 0)} | {levels.get(3, 0)} | "
            f"{s['changed_requirements']} | {s['test_groups_within_size']} | "
            f"{s['groups_passing_individual_checks']} | {s['joint_feasible_test_groups']} | "
            f"{s['joint_infeasible_test_groups']} | {s['undetermined_test_groups']} | "
            f"{s['feasible_three_project_tests']} | {s['feasible_four_project_tests']} |"
        )
    lines += [
        "", "## Kiểm tra gộp nhánh", "",
        "Mapping khảo sát: " + (", ".join(
            f"`{source} → {target}`" for source, target in terminal_merges.items()
        ) or "không có") + ".", "",
        "| Phương án | Số mã sau gộp | Câu đổi nhãn so với nguồn | Ràng buộc hỗ trợ tương đương |",
        "|---|---:|---:|---|",
    ]
    for s in summaries:
        check = s.get("terminal_merge_check")
        if check:
            equivalent = "Có" if check["equivalent_feasibility_constraints"] else "Không"
            lines.append(f"| {s['scenario']} | {check['labels_after_merge']} | "
                         f"{check['changed_requirements_from_source']} | {equivalent} |")
    lines += [
        "", "## Đọc bảng chi tiết", "",
        "`taxonomy_feasibility.csv` chỉ liệt kê các nhóm vượt kiểm tra riêng từng mã rồi được kiểm tra đồng thời.", "",
        "- `scenario`: tên phương án trong cấu hình khảo sát.",
        "- `test_id`, `test_projects`, `test_requirements`, `test_ratio`: nhóm test và quy mô.",
        "- `joint_status`: `feasible` có nghiệm; `infeasible` đã duyệt hết mà không có nghiệm; "
        "`undetermined` dừng tại giới hạn tìm kiếm nên chưa kết luận.",
        "- `proof_train_projects`, `proof_validation_projects`: một bộ chia chứng minh sự tồn tại của nghiệm.",
        "- `proof_train_requirements`, `proof_validation_requirements`: số câu trong bộ chia chứng minh.",
        "- `search_nodes`: số trạng thái tìm kiếm đã xét.", "",
        "Số nhóm khả thi là số tập dự án test khác nhau, không phải tổng số cách chia ba tập. "
        "Bộ chia chứng minh chưa được tối ưu tỷ lệ train–validation.", "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output")
    parser.add_argument("--node-limit", type=int, default=200_000)
    args = parser.parse_args()
    if args.node_limit < 1:
        parser.error("--node-limit must be positive")
    rows, taxonomy, constraints, groups = load_inputs(ROOT)
    proposals = json.loads((ROOT / "taxonomy_proposals.json").read_text(encoding="utf-8-sig"))
    if not proposals.get("scenarios"):
        raise ValueError("At least one taxonomy proposal is required.")
    records, summaries = [], []
    for name, extra in proposals["scenarios"].items():
        overlap = set(proposals["shared_mapping"]) & set(extra)
        if any(proposals["shared_mapping"][code] != extra[code] for code in overlap):
            raise ValueError("Conflicting shared and scenario mappings.")
        mapping = {**proposals["shared_mapping"], **extra}
        checked, summary = inspect_scenario(
            rows, taxonomy, constraints, mapping, name, args.node_limit, groups,
            proposals.get("terminal_merge_candidates"),
        )
        records.extend(checked)
        summaries.append(summary)
        print(json.dumps(summary, ensure_ascii=False))
    args.output.mkdir(parents=True, exist_ok=True)
    csv_path = args.output / "taxonomy_feasibility.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    report_path = args.output / "survey_report.md"
    report_path.write_text(build_report(
        rows, taxonomy, constraints, summaries, proposals.get("terminal_merge_candidates", {}),
    ), encoding="utf-8")
    print(f"Wrote {csv_path}")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()
