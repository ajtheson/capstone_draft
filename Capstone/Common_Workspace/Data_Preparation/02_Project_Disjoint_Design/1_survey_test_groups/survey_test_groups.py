"""Enumerate project test groups and diagnose original-label support.

This survey does not change annotations, prune the taxonomy, certify joint
train-validation feasibility, compute text distances or select a test set.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
REQUIRED_COLUMNS = ("project_id", "requirement", "label")
PARENT_NAMES = {
    "1.1": "System / Software Functional Capabilities",
    "1.2": "Interface Functions",
    "1.3": "Operational and Mode Functions",
    "1.4": "Information Management Functions",
    "1.5": "Verification-Related Functional Capabilities",
    "1.6": "Life-Cycle Sustainment and Support Functions",
    "2.1": "Performance efficiency",
    "2.2": "Compatibility",
    "2.3": "Usability",
    "2.4": "Reliability",
    "2.5": "Security",
    "2.6": "Maintainability",
    "2.7": "Portability",
}
FIELDS = (
    "test_id", "test_projects", "test_project_count", "test_requirements",
    "test_ratio", "development_requirements", "labels_missing_from_test",
    "labels_with_insufficient_remaining_requirements",
    "labels_with_indivisible_remaining_support", "labels_needing_review_count",
)


def read_dataset(path: Path) -> list[dict[str, str]]:
    """Read the three-column CSV without changing its contents or labels."""
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != REQUIRED_COLUMNS:
            raise ValueError(f"Expected CSV columns {REQUIRED_COLUMNS}.")
        rows = []
        for number, row in enumerate(reader, 2):
            if None in row or any(row.get(key) is None for key in REQUIRED_COLUMNS):
                raise ValueError(f"CSV row {number}: incorrect number of columns.")
            rows.append(row)
    return rows


def validate_rows(rows: list[dict[str, str]]) -> list[str]:
    issues = []
    for number, row in enumerate(rows, 2):
        for key in REQUIRED_COLUMNS:
            if not row[key].strip():
                issues.append(f"CSV row {number}: empty {key}.")
        project = row["project_id"]
        if not re.fullmatch(r"[1-9][0-9]*", project):
            issues.append(f"CSV row {number}: project_id must be a positive integer without leading zeros.")
    return issues


def order(code: str) -> tuple[int, ...]:
    return tuple(int(part) for part in code.split("."))


def ancestors(labels) -> set[str]:
    expanded = set()
    for label in labels:
        parts = label.split(".")
        expanded.update(".".join(parts[:level]) for level in range(1, len(parts) + 1))
    return expanded


def read_taxonomy(path: Path) -> dict[str, str]:
    """Read label tables and include their ancestors in the taxonomy."""
    pattern = re.compile(r"^\|\s*\*\*([12](?:\.\d+){0,2})\*\*\s*\|\s*([^|]+?)\s*\|")
    result = {"1": "Functional Requirements", "2": "Non-Functional Requirements"}
    matched = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        match = pattern.match(line)
        if match:
            code, name = match.groups()
            for parent in ancestors([code]) - {code}:
                result.setdefault(parent, PARENT_NAMES.get(parent, f"Taxonomy parent {parent}"))
            result[code] = name.strip()
            matched += 1
    if not matched:
        raise ValueError("No taxonomy label table found in the guideline.")
    return result


def build_project_data(rows):
    sizes = Counter()
    support = defaultdict(Counter)
    totals = Counter()
    label_projects = defaultdict(set)
    for row in rows:
        project = row["project_id"]
        sizes[project] += 1
        labels = [part.strip() for part in row["label"].split(",")]
        for code in ancestors(labels):
            support[project][code] += 1
            totals[code] += 1
            label_projects[code].add(project)
    return sorted(sizes, key=int), dict(sizes), support, totals, label_projects


def validate_config(config: dict) -> None:
    project_counts = config["test_project_counts"]
    if not project_counts or any(type(n) is not int or n < 1 for n in project_counts):
        raise ValueError("Test project counts must be positive integers.")
    if len(set(project_counts)) != len(project_counts):
        raise ValueError("Test project counts must not contain duplicates.")
    ratios = config["test_requirement_ratio"]
    low, high = ratios["min"], ratios["max"]
    if not all(type(x) in (int, float) and math.isfinite(x) for x in (low, high)):
        raise ValueError("Test ratio bounds must be finite numbers.")
    if not 0 < low <= high < 1:
        raise ValueError("Test ratio bounds must satisfy 0 < min <= max < 1.")
    for split in ("train", "validation", "test"):
        value = config["minimum_label_support"][split]
        if type(value) is not int or value < 1:
            raise ValueError("Minimum label support must be positive integers.")


def single_label_possible(project_counts: list[int], train_min: int, val_min: int) -> bool:
    """Exact subset-sum check for ONE label when projects cannot be divided.

    A validation subset must have support in [val_min, total - train_min].
    Passing this check separately for each label does not prove that the same
    subset of projects works for all labels at once.
    """
    positive = [n for n in project_counts if n > 0]
    upper = sum(positive) - train_min
    if upper < val_min:
        return False
    if val_min == 1:
        return any(n <= upper for n in positive)
    reachable = 1
    mask = (1 << (upper + 1)) - 1
    for count in positive:
        reachable = (reachable | (reachable << count)) & mask
    return bool(reachable >> val_min)


def survey(rows: list[dict[str, str]], taxonomy: dict[str, str], config: dict):
    projects, sizes, support, totals, label_projects = build_project_data(rows)
    observed = sorted(totals, key=order)
    minimums = config["minimum_label_support"]
    ratios = config["test_requirement_ratio"]
    statistics = {
        "examined": Counter(), "within_size": Counter(),
        "missing_test": Counter(), "too_few_remaining": Counter(),
        "indivisible_remaining": Counter(),
    }
    groups = []
    for count in sorted(config["test_project_counts"]):
        for test_projects in itertools.combinations(projects, count):
            statistics["examined"][count] += 1
            test_size = sum(sizes[p] for p in test_projects)
            ratio = test_size / len(rows)
            if not ratios["min"] <= ratio <= ratios["max"]:
                continue
            statistics["within_size"][count] += 1
            test_set = set(test_projects)
            remaining = [p for p in projects if p not in test_set]
            test_support = Counter()
            for project in test_projects:
                test_support.update(support[project])
            missing, too_few, indivisible = [], [], []
            for code in observed:
                if test_support[code] < minimums["test"]:
                    missing.append(code)
                available = totals[code] - test_support[code]
                if available < minimums["train"] + minimums["validation"]:
                    too_few.append(code)
                elif not single_label_possible(
                    [support[p][code] for p in remaining],
                    minimums["train"], minimums["validation"],
                ):
                    indivisible.append(code)
            statistics["missing_test"].update(missing)
            statistics["too_few_remaining"].update(too_few)
            statistics["indivisible_remaining"].update(indivisible)
            groups.append({
                "test_id": f"T{len(groups) + 1:04d}",
                "test_projects": ",".join(test_projects),
                "test_project_count": count,
                "test_requirements": test_size,
                "test_ratio": f"{ratio:.10f}",
                "development_requirements": len(rows) - test_size,
                "labels_missing_from_test": ",".join(missing),
                "labels_with_insufficient_remaining_requirements": ",".join(too_few),
                "labels_with_indivisible_remaining_support": ",".join(indivisible),
                "labels_needing_review_count": len(set(missing + too_few + indivisible)),
            })
    absent = sorted(set(taxonomy) - set(observed), key=order)
    global_obstacles = [
        code for code in observed
        if totals[code] < sum(minimums.values()) or len(label_projects[code]) < 3
    ]
    return groups, statistics, totals, label_projects, absent, global_obstacles


def build_report(rows, taxonomy, config, groups, stats, totals, label_projects,
                 absent, global_obstacles) -> str:
    minimums = config["minimum_label_support"]
    ratios = config["test_requirement_ratio"]
    low = math.ceil(len(rows) * ratios["min"])
    high = math.floor(len(rows) * ratios["max"])
    lines = [
        "# Khảo sát tổ hợp dự án test", "",
        f"- Dữ liệu nguồn: {len(rows):,} requirement, {len({r['project_id'] for r in rows})} dự án.",
        f"- Taxonomy nguồn: {len(taxonomy)} mã; {len(totals)} mã có mẫu, {len(absent)} mã không có mẫu.",
        f"- Test gồm {', '.join(map(str, sorted(config['test_project_counts'])))} dự án; "
        f"chiếm {ratios['min']:.0%}–{ratios['max']:.0%} requirement, tương ứng {low}–{high} câu.",
        f"- Ngưỡng khảo sát hỗ trợ từng mã: train {minimums['train']}, validation {minimums['validation']}, "
        f"test {minimums['test']} requirement.",
        "- Nhãn con hỗ trợ tổ tiên; mỗi requirement được đếm một lần cho mỗi mã.",
        "",
        "## Phạm vi duyệt", "",
        "| Số dự án test | Tổng tổ hợp đã xét | Tổ hợp đạt quy mô |",
        "|---|---:|---:|",
    ]
    for count in sorted(config["test_project_counts"]):
        lines.append(f"| {count} | {stats['examined'][count]} | {stats['within_size'][count]} |")
    lines += [
        "", f"Tổng cộng **{len(groups)} tổ hợp** đạt quy mô. Đây là duyệt toàn bộ tổ hợp "
        "có số dự án quy định, không lấy ngẫu nhiên và không giới hạn ở một số candidate đầu tiên.", "",
        "## Nhãn cần xem xét ở mức toàn dataset", "",
        "Mã không có mẫu: " + (", ".join(absent) or "không có") + ".", "",
        "Các mã có mẫu nhưng không đạt điều kiện cần để phân bổ theo nguyên dự án:", "",
        "| Mã | Tên | Requirement | Dự án hỗ trợ |",
        "|---|---|---:|---:|",
    ]
    for code in global_obstacles:
        lines.append(f"| {code} | {taxonomy[code]} | {totals[code]} | {len(label_projects[code])} |")
    lines += [
        "", "Đủ tổng số mẫu và số dự án chỉ là điều kiện cần.", "",
        "## Ý nghĩa các cột trong test_groups.csv", "",
        "- `test_id`: mã nhận diện tổ hợp theo thứ tự duyệt, không phải thứ hạng.",
        "- `test_projects`, `test_project_count`: danh sách và số dự án test.",
        "- `test_requirements`, `test_ratio`: số câu và tỷ lệ test trên toàn dataset.",
        "- `development_requirements`: số câu còn lại để chia train–validation.",
        "- `labels_missing_from_test`: mã có mẫu trong dataset nhưng test chưa đủ hỗ trợ.",
        "- `labels_with_insufficient_remaining_requirements`: phần còn lại không đủ tổng "
        "mẫu cho train và validation, kể cả khi được chia theo từng câu.",
        "- `labels_with_indivisible_remaining_support`: đủ tổng mẫu nhưng không phân bổ "
        "được RIÊNG mã đó vào train–validation khi giữ nguyên dự án.",
        "- `labels_needing_review_count`: số mã có mẫu thuộc ít nhất một nhóm trở ngại trên. "
        "Không cộng ba nhóm vì một mã có thể thuộc nhiều nhóm. "
        "Các mã không có mẫu được ghi riêng trong báo cáo.", "",
        "Ví dụ: phần còn lại có hỗ trợ một mã là 2 câu ở dự án A và 2 câu ở dự án B. "
        "Tổng là 4 nhưng không thể chia nguyên dự án thành train ≥ 3 và validation ≥ 1.", "",
        "## Tần suất trở ngại theo mã có mẫu", "",
        "Mỗi ô là số tổ hợp test có trở ngại tương ứng; một mã có thể xuất hiện ở nhiều cột.", "",
        "| Mã | Test thiếu hỗ trợ | Phần còn lại thiếu tổng mẫu | Đủ tổng mẫu nhưng không tách được dự án |",
        "|---|---:|---:|---:|",
    ]
    for code in sorted(totals, key=order):
        values = [stats[key][code] for key in ("missing_test", "too_few_remaining", "indivisible_remaining")]
        if any(values):
            lines.append(f"| {code} | {values[0]} | {values[1]} | {values[2]} |")
    lines += [
        "", "## Một số tổ hợp để đọc chi tiết", "",
        "Bảng minh họa tối đa 10 tổ hợp có ít mã cần xem xét nhất, "
        "đồng hạng theo mã tổ hợp. Đây không phải danh sách test được chọn và "
        "không chứng minh số phép cắt tối thiểu: mã cha và con có thể cùng được đếm.", "",
        "| Mã | Dự án test | Requirement test | Tỷ lệ test | Số mã cần xem xét |",
        "|---|---|---:|---:|---:|",
    ]
    for group in sorted(groups, key=lambda g: (g["labels_needing_review_count"], g["test_id"]))[:10]:
        lines.append(f"| {group['test_id']} | {group['test_projects']} | "
                     f"{group['test_requirements']} | {float(group['test_ratio']):.2%} | "
                     f"{group['labels_needing_review_count']} |")
    lines += [
        "", "## Phạm vi kết quả", "",
        "- Các dòng CSV là tổ hợp TEST đạt quy mô, chưa phải bộ train–validation–test hợp lệ.",
        "- Kiểm tra từng mã riêng lẻ chưa chứng minh tồn tại một cách chia đáp ứng mọi mã đồng thời.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "input" / "final_dataset.csv")
    parser.add_argument("--taxonomy", type=Path,
                        default=ROOT / "input" / "annotation_guildline_en.md")
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--output", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8-sig"))
    validate_config(config)
    source = args.input.read_bytes()
    rows = read_dataset(args.input)
    issues = validate_rows(rows)
    if not rows:
        issues.append("The source dataset is empty.")
    taxonomy = read_taxonomy(args.taxonomy)
    for number, row in enumerate(rows, 2):
        direct = (row.get("label") or "").split(",")
        if any(not code.strip() or code.strip() not in taxonomy for code in direct):
            issues.append(f"CSV row {number}: invalid or zero label.")
    if issues:
        raise ValueError("\n".join(issues[:20]))
    csv_path = args.output / "test_groups.csv"
    report_path = args.output / "survey_report.md"
    inputs = {path.resolve() for path in (args.input, args.taxonomy, args.config)}
    if any(path.resolve() in inputs for path in (csv_path, report_path)):
        raise ValueError("Outputs must not overwrite inputs.")
    results = survey(rows, taxonomy, config)
    groups, stats, *_ = results
    args.output.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(groups)
    report_path.write_text(build_report(rows, taxonomy, config, *results), encoding="utf-8")
    if args.input.read_bytes() != source:
        raise AssertionError("The source CSV was modified.")
    print(f"Examined {sum(stats['examined'].values())} test project groups; "
          f"{len(groups)} meet the test-size constraints.")
    print(f"Wrote {csv_path}")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()
