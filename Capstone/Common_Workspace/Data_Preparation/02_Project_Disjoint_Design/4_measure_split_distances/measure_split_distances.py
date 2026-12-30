"""Measure train-test text differences and label divergence for fixed partitions."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import re

from distance_metrics import (
    SbertEncoder, TfidfCentroid, bernoulli_js_divergence,
    cosine_similarity, oov_statistics, sbert_text, token_rows,
)

ROOT = Path(__file__).resolve().parent
TEXT_FIELDS = ("oov_rate", "oov_unseen_tokens", "oov_target_tokens", "tfidf_cosine", "sbert_cosine")
MAIN_FIELDS = (
    "test_id", "train_projects", "validation_projects", "test_projects",
    "train_requirements", "validation_requirements", "test_requirements",
    *TEXT_FIELDS, "label_jsd_L1", "label_jsd_L2", "label_jsd_L3",
    "train_sbert_truncated_requirements", "test_sbert_truncated_requirements",
)
PROJECT_FIELDS = (
    "test_id", "test_project_id", "train_requirements", "test_project_requirements",
    *TEXT_FIELDS, "test_project_sbert_truncated_requirements",
)


def read_csv(path, required):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError(f"Missing columns in {path.name}.")
        rows = list(reader)
    if not rows or any(None in row or any(row.get(key) is None for key in required) for row in rows):
        raise ValueError(f"Empty or malformed CSV: {path.name}.")
    return rows


def load_inputs():
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
    for key in ("sbert_max_seq_length", "sbert_batch_size"):
        if type(config.get(key)) is not int or config[key] < 1:
            raise ValueError(f"{key} must be a positive integer.")
    if not isinstance(config.get("sbert_model"), str) or not config["sbert_model"].strip():
        raise ValueError("A SBERT model must be specified.")
    if not isinstance(config.get("sbert_device"), str) or not config["sbert_device"].strip():
        raise ValueError("A SBERT device must be specified.")
    taxonomy = json.loads((ROOT / "input" / "taxonomy_reduced.json").read_text(encoding="utf-8-sig"))
    nodes = taxonomy["nodes"]
    codes = {node["code"] for node in nodes}
    if not codes or len(codes) != len(nodes):
        raise ValueError("Taxonomy codes must be nonempty and unique.")
    for node in nodes:
        code = node["code"]
        if not re.fullmatch(r"[12](?:\.[1-9][0-9]*){0,2}", code):
            raise ValueError(f"Invalid taxonomy code: {code}.")
        parent = code.rsplit(".", 1)[0] if "." in code else None
        if (node["level"] != len(code.split(".")) or node["parent"] != parent
                or parent is not None and parent not in codes
                or node["terminal"] != (not any(c.startswith(code + ".") for c in codes))):
            raise ValueError(f"Inconsistent taxonomy node: {code}.")
    if {node["level"] for node in nodes} != {1, 2, 3}:
        raise ValueError("The taxonomy must contain all three levels.")
    minimums = taxonomy["minimum_label_support"]
    if any(type(minimums.get(s)) is not int or minimums[s] < 1 for s in ("train", "validation", "test")):
        raise ValueError("Minimum label support must be positive integers.")
    data = read_csv(ROOT / "input" / "dataset_reduced.csv", ("project_id", "requirement", "label"))
    projects, support = defaultdict(list), defaultdict(Counter)
    for number, row in enumerate(data, 2):
        project = row["project_id"]
        if not re.fullmatch(r"[1-9][0-9]*", project) or not row["requirement"].strip():
            raise ValueError(f"CSV row {number}: invalid project or empty requirement.")
        labels = [c.strip() for c in row["label"].split(",")]
        if any(c not in codes for c in labels):
            raise ValueError(f"CSV row {number}: invalid or zero label.")
        expanded = {".".join(c.split(".")[:i]) for c in labels for i in range(1, len(c.split(".")) + 1)}
        projects[project].append(row)
        support[project].update(expanded)
    for node in nodes:
        code = node["code"]
        if (sum(s[code] for s in support.values()) != node["requirements"]
                or sum(s[code] > 0 for s in support.values()) != node["projects"]):
            raise ValueError(f"Taxonomy support differs from the dataset: {code}.")
    candidates = read_csv(ROOT / "input" / "split_candidates.csv", (
        "test_id", "train_projects", "validation_projects", "test_projects",
        "train_requirements", "validation_requirements", "test_requirements",
    ))
    verified = {g["test_id"]: g for g in taxonomy["verified_test_groups"]}
    if len(verified) != len(taxonomy["verified_test_groups"]):
        raise ValueError("Duplicate verified test identifiers.")
    seen = set()
    for candidate in candidates:
        test_id = candidate["test_id"]
        if test_id in seen or test_id not in verified:
            raise ValueError("Duplicate or unverified candidate identifier.")
        seen.add(test_id)
        assigned = set()
        for split in ("train", "validation", "test"):
            ids = candidate[f"{split}_projects"].split(",")
            if (not ids or len(ids) != len(set(ids)) or assigned.intersection(ids)
                    or not set(ids).issubset(projects) or ids != sorted(ids, key=int)):
                raise ValueError(f"{test_id}: empty, overlapping or invalid project sets.")
            assigned.update(ids)
            n = sum(len(projects[p]) for p in ids)
            if n != int(candidate[f"{split}_requirements"]):
                raise ValueError(f"{test_id}: incorrect {split} requirement count.")
            if any(sum(support[p][code] for p in ids) < minimums[split] for code in codes):
                raise ValueError(f"{test_id}: insufficient {split} label support.")
        if assigned != set(projects):
            raise ValueError(f"{test_id}: incomplete project coverage.")
        test = candidate["test_projects"].split(",")
        test_n = int(candidate["test_requirements"])
        bounds = taxonomy["test_requirement_ratio"]
        if (test != verified[test_id]["test_projects"]
                or test_n != verified[test_id]["test_requirements"]
                or len(test) not in taxonomy["test_project_counts"]
                or not bounds["min"] <= test_n / len(data) <= bounds["max"]):
            raise ValueError(f"{test_id}: test does not match the verified group.")
    if seen != set(verified):
        raise ValueError("Candidate CSV and taxonomy contain different test groups.")
    candidates.sort(key=lambda c: c["test_id"])
    return config, taxonomy, projects, support, candidates


def build_embedding_cache(projects, config, allow_download):
    encoder = SbertEncoder(
        config["sbert_model"], max_seq_length=config["sbert_max_seq_length"],
        batch_size=config["sbert_batch_size"], device=config["sbert_device"],
        local_files_only=not allow_download,
    )
    cache, dimension = {}, None
    ids = sorted(projects, key=int)
    for i, project in enumerate(ids, 1):
        texts = [sbert_text(row["requirement"]) for row in projects[project]]
        print(f"SBERT {i}/{len(ids)}: project {project}, {len(texts)} requirements", flush=True)
        vectors, truncated = encoder.encode(texts)
        if len(vectors) != len(texts) or not 0 <= truncated <= len(texts):
            raise ValueError("Incorrect embedding or truncation counts.")
        for vector in vectors:
            if dimension is None:
                dimension = len(vector)
            if not dimension or len(vector) != dimension or not all(math.isfinite(v) for v in vector):
                raise ValueError("Inconsistent or nonfinite SBERT embeddings.")
            if abs(math.sqrt(math.fsum(v * v for v in vector)) - 1) > 1e-5:
                raise ValueError("SBERT embeddings are not L2 normalized.")
        cache[project] = {
            "centroid": encoder.centroid(vectors), "requirements": len(texts), "truncated": truncated,
        }
    return cache


def aggregate_embeddings(ids, cache):
    n = sum(cache[p]["requirements"] for p in ids)
    dimension = len(cache[ids[0]]["centroid"])
    return [math.fsum(cache[p]["centroid"][j] * cache[p]["requirements"] for p in ids) / n
            for j in range(dimension)]


def label_divergence(train, test, projects, support, nodes):
    train_n = sum(len(projects[p]) for p in train)
    test_n = sum(len(projects[p]) for p in test)
    levels = {1: [], 2: [], 3: []}
    for node in nodes:
        code = node["code"]
        p = sum(support[project][code] for project in train) / train_n
        q = sum(support[project][code] for project in test) / test_n
        levels[node["level"]].append(bernoulli_js_divergence(p, q))
    return {f"label_jsd_L{level}": math.fsum(values) / len(values) for level, values in levels.items()}


def checked_value(value, name, lower, upper):
    if value is None or not math.isfinite(value) or not lower - 1e-10 <= value <= upper + 1e-10:
        raise ValueError(f"Undefined or out-of-range {name}: {value}.")
    return min(upper, max(lower, value))


def measure_candidate(candidate, taxonomy, projects, support, tokens, cache):
    train = candidate["train_projects"].split(",")
    test = candidate["test_projects"].split(",")
    train_tokens = [row for p in train for row in tokens[p]]
    vectorizer = TfidfCentroid().fit(train_tokens)
    train_tfidf = vectorizer.centroid_from_rows(train_tokens)
    train_sbert = aggregate_embeddings(train, cache) if cache is not None else None

    def compare(target):
        target_tokens = [row for p in target for row in tokens[p]]
        oov = oov_statistics(train_tokens, target_tokens)
        tfidf = vectorizer.sparse_cosine(train_tfidf, vectorizer.centroid_from_rows(target_tokens))
        sbert = cosine_similarity(train_sbert, aggregate_embeddings(target, cache)) if cache is not None else None
        return {
            "oov_rate": checked_value(oov["rate"], "OOV rate", 0, 1),
            "oov_unseen_tokens": oov["unseen_tokens"], "oov_target_tokens": oov["target_tokens"],
            "tfidf_cosine": checked_value(tfidf, "TF-IDF cosine", 0, 1),
            "sbert_cosine": checked_value(sbert, "SBERT cosine", -1, 1) if cache is not None else None,
        }

    summary = {
        key: candidate[key] for key in (
            "test_id", "train_projects", "validation_projects", "test_projects",
            "train_requirements", "validation_requirements", "test_requirements",
        )
    }
    summary.update(compare(test))
    summary.update(label_divergence(train, test, projects, support, taxonomy["nodes"]))
    summary["train_sbert_truncated_requirements"] = sum(cache[p]["truncated"] for p in train) if cache is not None else None
    summary["test_sbert_truncated_requirements"] = sum(cache[p]["truncated"] for p in test) if cache is not None else None
    details = [{
        "test_id": candidate["test_id"], "test_project_id": p,
        "train_requirements": candidate["train_requirements"], "test_project_requirements": len(projects[p]),
        **compare([p]), "test_project_sbert_truncated_requirements": cache[p]["truncated"] if cache is not None else None,
    } for p in test]
    if (sum(row["oov_unseen_tokens"] for row in details) != summary["oov_unseen_tokens"]
            or sum(row["oov_target_tokens"] for row in details) != summary["oov_target_tokens"]):
        raise AssertionError("Pooled OOV counts differ from project counts.")
    return summary, details


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output")
    parser.add_argument("--check-inputs", action="store_true")
    parser.add_argument("--max-candidates", type=int)
    parser.add_argument("--skip-sbert", action="store_true")
    parser.add_argument("--allow-model-download", action="store_true")
    args = parser.parse_args()
    if args.max_candidates is not None and args.max_candidates < 1:
        parser.error("--max-candidates must be positive")
    if not args.check_inputs and (args.max_candidates is not None or args.skip_sbert):
        if args.output.resolve() == (ROOT / "output").resolve():
            parser.error("Trial or lexical-only runs require a separate --output directory")
    config, taxonomy, projects, support, candidates = load_inputs()
    n = sum(map(len, projects.values()))
    project_rows = sum(len(c["test_projects"].split(",")) for c in candidates)
    print(f"Inputs OK: {n} requirements, {len(projects)} projects, {len(taxonomy['nodes'])} labels; "
          f"{len(candidates)} candidates, {project_rows} project comparisons.", flush=True)
    if args.check_inputs:
        return
    if args.max_candidates is not None:
        candidates = candidates[:args.max_candidates]
    tokens = {p: token_rows(row["requirement"] for row in rows) for p, rows in projects.items()}
    needed = {p for candidate in candidates for split in ("train", "test")
              for p in candidate[f"{split}_projects"].split(",")}
    active_projects = {p: projects[p] for p in sorted(needed, key=int)}
    cache = None if args.skip_sbert else build_embedding_cache(active_projects, config, args.allow_model_download)
    if args.skip_sbert:
        print("SBERT skipped; SBERT and truncation columns will be empty.", flush=True)
    summaries, details = [], []
    for candidate in candidates:
        summary, by_project = measure_candidate(candidate, taxonomy, projects, support, tokens, cache)
        summaries.append(summary)
        details.extend(by_project)
        print(f"{candidate['test_id']}: OOV={summary['oov_rate']:.6f}; "
              f"TF-IDF cosine={summary['tfidf_cosine']:.6f}; SBERT cosine={summary['sbert_cosine']}", flush=True)
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output / "split_metrics.csv", MAIN_FIELDS, summaries)
    write_csv(args.output / "split_metrics_by_project.csv", PROJECT_FIELDS, details)
    print(f"Wrote {len(summaries)} candidate rows and {len(details)} project rows to {args.output}")


if __name__ == "__main__":
    main()
