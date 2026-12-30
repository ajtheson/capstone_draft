"""Apply the supplied taxonomy mapping and export independently verified data."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from taxonomy_support import (
    REQUIRED_COLUMNS, ancestors, apply_mapping, build_project_data,
    inspect_scenario, load_inputs, order, read_dataset, split_labels,
    verify_witnesses,
)

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output")
    parser.add_argument("--node-limit", type=int, default=200_000)
    args = parser.parse_args()
    if args.node_limit < 1:
        parser.error("--node-limit must be positive")
    rows, taxonomy, constraints, groups = load_inputs(ROOT)
    config = json.loads((ROOT / "taxonomy_mapping.json").read_text(encoding="utf-8-sig"))
    mapping = config["mapping"]
    excluded = config["remove_unobserved_codes"]
    if len(excluded) != len(set(excluded)) or not set(excluded).issubset(taxonomy):
        raise ValueError("Removed codes must be unique source taxonomy codes.")
    if set(excluded) & (set(mapping) | set(mapping.values())):
        raise ValueError("Removed unobserved codes must be separate from mapping sources and targets.")
    original_totals = build_project_data(rows)[3]
    if any(original_totals[code] for code in excluded):
        raise ValueError("A code configured as unobserved has positive examples.")
    reduced = apply_mapping(rows, mapping, taxonomy)
    projects, _, _, totals, label_projects = build_project_data(reduced)
    retained = set(taxonomy) - set(mapping) - set(excluded)
    if retained != set(totals):
        raise ValueError("The supplied mapping and removal list do not match observed retained codes.")
    codes = sorted(retained, key=order)
    if any(not ancestors([code]).issubset(retained) for code in codes):
        raise ValueError("The retained taxonomy is missing an ancestor.")
    records, summary = inspect_scenario(
        rows, taxonomy, constraints, mapping, config["name"], args.node_limit, groups,
    )
    if summary["undetermined_test_groups"]:
        raise ValueError("Some groups remain undetermined; increase --node-limit.")
    verified = verify_witnesses(reduced, codes, records, constraints)
    if not verified:
        raise ValueError("No verified test group satisfies the supplied constraints.")
    nodes = [{
        "code": code, "name": taxonomy[code], "level": len(code.split(".")),
        "parent": code.rsplit(".", 1)[0] if "." in code else None,
        "terminal": not any(other.startswith(code + ".") for other in codes),
        "requirements": totals[code], "projects": len(label_projects[code]),
    } for code in codes]
    removed_mapping = {}
    for code in sorted(set(taxonomy) - retained, key=order):
        candidates = ancestors([code]) & retained
        if not candidates:
            raise ValueError(f"No retained ancestor for removed code {code}.")
        removed_mapping[code] = max(candidates, key=lambda c: len(c.split(".")))
    info = {
        "selected_scenario": config["name"],
        "applied_mapping": mapping,
        "removed_code_to_retained_ancestor": removed_mapping,
        "removed_codes_without_observations": sorted(excluded, key=order),
        "minimum_label_support": constraints["minimum_label_support"],
        "test_project_counts": constraints["test_project_counts"],
        "test_requirement_ratio": constraints["test_requirement_ratio"],
        "verified_test_groups": verified,
        "test_selected": False,
        "train_validation_selected": False,
        "nodes": nodes,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    dataset_path = args.output / "dataset_reduced.csv"
    with dataset_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUIRED_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(reduced)
    reread = read_dataset(dataset_path)
    if reread != reduced or len(reread) != len(rows):
        raise AssertionError("The dataset failed round-trip verification.")
    if any(a["project_id"] != b["project_id"] or a["requirement"] != b["requirement"]
           for a, b in zip(rows, reread)):
        raise AssertionError("Project, text or row order changed.")
    taxonomy_path = args.output / "taxonomy_reduced.json"
    taxonomy_path.write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = ("test_id", "test_projects", "test_project_count", "test_requirements", "test_ratio")
    feasible_path = args.output / "feasible_test_groups.csv"
    with feasible_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows({
            "test_id": group["test_id"], "test_projects": ",".join(group["test_projects"]),
            "test_project_count": len(group["test_projects"]),
            "test_requirements": group["test_requirements"],
            "test_ratio": f"{group['test_ratio']:.10f}",
        } for group in verified)
    from plot_taxonomy import draw_taxonomy
    draw_taxonomy(taxonomy_path, args.output / "taxonomy_tree.png")
    print(json.dumps({
        "requirements": len(reduced), "projects": len(projects),
        "labels": len(codes), "levels": dict(Counter(n["level"] for n in nodes)),
        "changed_requirements": summary["changed_requirements"],
        "verified_test_groups": len(verified),
    }, ensure_ascii=False))
    print(f"Wrote {dataset_path}")
    print(f"Wrote {taxonomy_path}")
    print(f"Wrote {feasible_path}")


if __name__ == "__main__":
    main()
