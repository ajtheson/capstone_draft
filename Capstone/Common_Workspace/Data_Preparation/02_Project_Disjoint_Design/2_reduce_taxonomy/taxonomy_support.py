"""Read local inputs, apply supplied mappings and check joint project support."""

from __future__ import annotations

import csv
import itertools
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Sequence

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


def canonical_endpoints(labels) -> list[str]:
    """Keep the deepest recorded code on each path, preserving other branches.

    Mapping two original children may produce a retained child and its parent.
    The retained child already implies that parent through ancestor expansion.
    """
    unique = set(labels)
    return sorted((code for code in unique if not any(other.startswith(code + ".") for other in unique)), key=order)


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


def split_labels(value: str) -> list[str]:
    """Split a comma-separated hierarchical label field."""
    return [part.strip() for part in value.split(",") if part.strip() and part.strip() != "0"]


@dataclass
class PartitionResult:
    status: str
    train_projects: list[str]
    validation_projects: list[str]
    nodes: int


def find_train_validation(
    projects: Sequence[str],
    project_support: Mapping[str, Mapping[str, int]],
    target_labels: Sequence[str],
    train_min: int,
    validation_min: int,
    *,
    node_limit: int = 200_000,
) -> PartitionResult:
    """Check all labels jointly with a bounded binary search over whole projects.

    Return one witness, not an optimal or randomly sampled validation set.
    Infeasible means the search was exhausted; a budget stop is undetermined.
    Ancestor constraints may be implied by retained descendants, but the
    returned witness is checked against the complete target set.
    """
    if min(train_min, validation_min, node_limit) < 1:
        raise ValueError("Minimum support and node limit must be positive.")
    if len(projects) != len(set(projects)) or len(target_labels) != len(set(target_labels)):
        raise ValueError("Projects and target labels must be unique.")
    if not target_labels:
        raise ValueError("At least one target label is required.")
    frontier = [c for c in target_labels if not any(d.startswith(c + ".") for d in target_labels)]
    supported_projects = {
        c: sum(project_support[p].get(c, 0) > 0 for p in projects) for c in frontier
    }
    ordered = sorted(projects, key=lambda p: (
        -sum(1 / max(1, supported_projects[c]) for c in frontier if project_support[p].get(c, 0)),
        int(p),
    ))
    values = [[project_support[p].get(c, 0) for c in frontier] for p in ordered]
    suffix = [[0] * len(frontier) for _ in range(len(ordered) + 1)]
    for i in range(len(ordered) - 1, -1, -1):
        suffix[i] = [a + b for a, b in zip(suffix[i + 1], values[i])]
    train = [0] * len(frontier)
    validation = [0] * len(frontier)
    assigned: dict[str, str] = {}
    witness: dict[str, str] | None = None
    nodes = 0
    limited = False

    def visit(index: int) -> None:
        nonlocal nodes, limited, witness
        if witness is not None or limited:
            return
        if nodes >= node_limit:
            limited = True
            return
        nodes += 1
        for j, remaining in enumerate(suffix[index]):
            if train[j] + remaining < train_min or validation[j] + remaining < validation_min:
                return
            if max(0, train_min - train[j]) + max(0, validation_min - validation[j]) > remaining:
                return
        if index == len(ordered):
            if set(assigned.values()) == {"train", "validation"}:
                witness = dict(assigned)
            return
        force_train = any(train[j] + remaining < train_min
                          for j, remaining in enumerate(suffix[index + 1]))
        force_validation = any(validation[j] + remaining < validation_min
                               for j, remaining in enumerate(suffix[index + 1]))
        if force_train and force_validation:
            return
        choices = ("train",) if force_train else ("validation",) if force_validation else ("train", "validation")
        project = ordered[index]
        for split in choices:
            target = train if split == "train" else validation
            assigned[project] = split
            for j, value in enumerate(values[index]):
                target[j] += value
            visit(index + 1)
            for j, value in enumerate(values[index]):
                target[j] -= value
            del assigned[project]
            if witness is not None or limited:
                break

    visit(0)
    if witness is None:
        return PartitionResult("undetermined" if limited else "infeasible", [], [], nodes)
    train_ids = sorted((p for p, split in witness.items() if split == "train"), key=int)
    val_ids = sorted((p for p, split in witness.items() if split == "validation"), key=int)
    for label in target_labels:
        if (sum(project_support[p].get(label, 0) for p in train_ids) < train_min
                or sum(project_support[p].get(label, 0) for p in val_ids) < validation_min):
            raise AssertionError("The witness failed full-label verification.")
    return PartitionResult("feasible", train_ids, val_ids, nodes)


def apply_mapping(rows, mapping, taxonomy):
    for source, target in mapping.items():
        if source not in taxonomy or target not in taxonomy or target not in ancestors([source]) - {source}:
            raise ValueError(f"Mapping must raise a known code to a strict ancestor: {source} -> {target}")
        if target in mapping:
            raise ValueError("Use direct final mapping targets, not a chain of mappings.")
    reduced = []
    for row in rows:
        mapped = {mapping.get(code, code) for code in split_labels(row["label"])}
        endpoints = canonical_endpoints(mapped)
        if ancestors(mapped) != ancestors(endpoints):
            raise AssertionError("Endpoint normalization changed the positive ancestor paths.")
        reduced.append({**row, "label": ",".join(endpoints)})
    if any(not row["label"] for row in reduced):
        raise ValueError("A requirement has no label after mapping.")
    return reduced



def passes_individual_checks(group, projects, support, totals, minimums):
    test_ids = set(group["test_projects"].split(","))
    remaining = [p for p in projects if p not in test_ids]
    for code, total in totals.items():
        test_count = sum(support[p][code] for p in test_ids)
        if test_count < minimums["test"]:
            return False
        if total - test_count < minimums["train"] + minimums["validation"]:
            return False
        if not single_label_possible(
            [support[p][code] for p in remaining],
            minimums["train"], minimums["validation"],
        ):
            return False
    return True


def read_test_groups(path, rows, constraints):
    sizes = Counter(row["project_id"] for row in rows)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"test_id", "test_projects", "test_project_count",
                    "test_requirements", "test_ratio", "development_requirements"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Test group CSV is missing required columns.")
        groups = list(reader)
    if not groups:
        raise ValueError("Test group CSV is empty.")
    seen_ids, seen_sets = set(), set()
    for group in groups:
        projects = group["test_projects"].split(",")
        if (len(projects) != len(set(projects)) or not set(projects).issubset(sizes)
                or projects != sorted(projects, key=int)):
            raise ValueError("A test group has repeated, unknown or unsorted projects.")
        test_key = tuple(projects)
        if not group["test_id"] or group["test_id"] in seen_ids or test_key in seen_sets:
            raise ValueError("Repeated or empty test group identifier or project set.")
        seen_ids.add(group["test_id"])
        seen_sets.add(test_key)
        size = sum(sizes[p] for p in projects)
        ratio = size / len(rows)
        bounds = constraints["test_requirement_ratio"]
        if (len(projects) not in constraints["test_project_counts"]
                or not bounds["min"] <= ratio <= bounds["max"]
                or int(group["test_project_count"]) != len(projects)
                or int(group["test_requirements"]) != size
                or int(group["development_requirements"]) != len(rows) - size
                or abs(float(group["test_ratio"]) - ratio) > 1e-9):
            raise ValueError("Test group size or ratio does not match the source data.")
        group["test_requirements"] = size
    expected = {
        ps for count in constraints["test_project_counts"]
        for ps in itertools.combinations(sorted(sizes, key=int), count)
        if constraints["test_requirement_ratio"]["min"]
        <= sum(sizes[p] for p in ps) / len(rows)
        <= constraints["test_requirement_ratio"]["max"]
    }
    if seen_sets != expected:
        raise ValueError("Test groups do not cover all size-eligible combinations.")
    return groups


def load_inputs(root):
    rows = read_dataset(root / "input" / "final_dataset.csv")
    if not rows:
        raise ValueError("The source dataset is empty.")
    issues = validate_rows(rows)
    taxonomy = read_taxonomy(root / "input" / "annotation_guildline_en.md")
    for number, row in enumerate(rows, 2):
        if any(not code.strip() or code.strip() not in taxonomy
               for code in row["label"].split(",")):
            issues.append(f"CSV row {number}: invalid or zero label.")
    if issues:
        raise ValueError("\n".join(issues[:20]))
    constraints = json.loads((root / "constraints.json").read_text(encoding="utf-8-sig"))
    validate_config(constraints)
    groups = read_test_groups(root / "input" / "test_groups.csv", rows, constraints)
    return rows, taxonomy, constraints, groups



def inspect_scenario(rows, taxonomy, constraints, mapping, name, node_limit, groups, terminal_merges=None):
    reduced = apply_mapping(rows, mapping, taxonomy)
    projects, sizes, support, totals, _ = build_project_data(reduced)
    targets = sorted(totals, key=order)
    if set(mapping).intersection(targets):
        raise ValueError("A code being raised still has retained descendants; map the full affected branch.")
    minimums = constraints["minimum_label_support"]
    results = []
    for group in groups:
        # Reject necessary-condition failures before the joint project search.
        if not passes_individual_checks(group, projects, support, totals, minimums):
            continue
        test_projects = group["test_projects"].split(",")
        remaining = [p for p in projects if p not in test_projects]
        result = find_train_validation(
            remaining, support, targets, minimums["train"], minimums["validation"],
            node_limit=node_limit,
        )
        if result.status == "feasible":
            assert not set(result.train_projects).intersection(result.validation_projects)
            assert set(result.train_projects + result.validation_projects + test_projects) == set(projects)
            assert all(sum(support[p][c] for p in test_projects) >= minimums["test"] for c in targets)
        results.append({
            "scenario": name,
            "test_id": group["test_id"],
            "test_projects": group["test_projects"],
            "test_requirements": group["test_requirements"],
            "test_ratio": group["test_ratio"],
            "joint_status": result.status,
            "proof_train_projects": ",".join(result.train_projects),
            "proof_validation_projects": ",".join(result.validation_projects),
            "proof_train_requirements": sum(sizes[p] for p in result.train_projects) if result.status == "feasible" else "",
            "proof_validation_requirements": sum(sizes[p] for p in result.validation_projects) if result.status == "feasible" else "",
            "search_nodes": result.nodes,
        })
    levels = Counter(len(c.split(".")) for c in targets)
    statuses = Counter(r["joint_status"] for r in results)
    summary = {
        "scenario": name,
        "labels": len(targets), "levels": dict(sorted(levels.items())),
        "changed_requirements": sum(set(split_labels(a["label"])) != set(split_labels(b["label"]))
                                    for a, b in zip(rows, reduced)),
        "test_groups_within_size": len(groups),
        "groups_passing_individual_checks": len(results),
        "joint_feasible_test_groups": statuses["feasible"],
        "joint_infeasible_test_groups": statuses["infeasible"],
        "undetermined_test_groups": statuses["undetermined"],
        "feasible_three_project_tests": sum(r["joint_status"] == "feasible" and len(r["test_projects"].split(",")) == 3 for r in results),
        "feasible_four_project_tests": sum(r["joint_status"] == "feasible" and len(r["test_projects"].split(",")) == 4 for r in results),
    }
    if terminal_merges:
        merged = apply_mapping(reduced, terminal_merges, taxonomy)
        _, _, merged_support, merged_totals, _ = build_project_data(merged)
        same_rows = all(
            (child in expanded) == (parent in expanded)
            for row in reduced
            for expanded in [ancestors(split_labels(row["label"]))]
            for child, parent in terminal_merges.items()
        )
        same_remaining_support = all(
            merged_support[p][c] == support[p][c] for p in projects for c in merged_totals
        )
        removed = set(totals) - set(merged_totals)
        summary["terminal_merge_check"] = {
            "mapping": terminal_merges,
            "labels_after_merge": len(merged_totals),
            "changed_requirements_from_source": sum(
                set(split_labels(a["label"])) != set(split_labels(b["label"])) for a, b in zip(rows, merged)
            ),
            "equivalent_feasibility_constraints": same_rows and same_remaining_support and removed == set(terminal_merges),
        }
    return results, summary


def verify_witnesses(rows, codes, records, constraints):
    """Recount support using direct prefix predicates for every retained code."""
    sizes = Counter(row["project_id"] for row in rows)
    project_support = {p: Counter() for p in sizes}
    for row in rows:
        direct = split_labels(row["label"])
        for code in codes:
            if any(label == code or label.startswith(code + ".") for label in direct):
                project_support[row["project_id"]][code] += 1
    minimums = constraints["minimum_label_support"]
    verified = []
    seen = set()
    for record in records:
        if record["joint_status"] != "feasible":
            continue
        parts = {
            "train": record["proof_train_projects"].split(","),
            "validation": record["proof_validation_projects"].split(","),
            "test": record["test_projects"].split(","),
        }
        assigned = set()
        for split, projects in parts.items():
            if not projects or len(projects) != len(set(projects)) or assigned.intersection(projects):
                raise AssertionError("A witness has empty, repeated or overlapping project sets.")
            if not set(projects).issubset(sizes):
                raise AssertionError("A witness refers to an unknown project.")
            assigned.update(projects)
            if any(sum(project_support[p][c] for p in projects) < minimums[split] for c in codes):
                raise AssertionError("A witness fails the full-label support check.")
        if assigned != set(sizes):
            raise AssertionError("A witness does not cover all projects.")
        test_key = tuple(sorted(parts["test"], key=int))
        if test_key in seen:
            raise AssertionError("Repeated test project group.")
        seen.add(test_key)
        test_size = sum(sizes[p] for p in parts["test"])
        ratio = test_size / len(rows)
        ratio_bounds = constraints["test_requirement_ratio"]
        if (len(test_key) not in constraints["test_project_counts"]
                or not ratio_bounds["min"] <= ratio <= ratio_bounds["max"]
                or test_size != record["test_requirements"]):
            raise AssertionError("A witness fails the test-size constraints.")
        verified.append({
            "test_id": record["test_id"],
            "test_projects": list(test_key),
            "test_requirements": test_size,
            "test_ratio": ratio,
        })
    return verified

