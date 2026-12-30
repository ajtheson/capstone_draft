"""Preprocess main and PROMISE without stopword removal or domain tags."""

from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path
import re

import nltk
from nltk.stem import WordNetLemmatizer

from text_preprocessing import count_words, preprocess_pipeline

ROOT = Path(__file__).resolve().parent
FIELDS = ("req_id", "project_id", "requirement_text", "label", "valid_labels",
          "word_count_before", "word_count_after", "processed_text")
DATASETS = (
    ("Main", "main.csv", "main_processed.csv"),
    ("PROMISE", "promise.csv", "promise_processed.csv"),
)


def ensure_resources(allow_download):
    for package, check in (
        ("wordnet", lambda: WordNetLemmatizer().lemmatize("requirements")),
    ):
        try:
            check()
        except LookupError as error:
            if not allow_download:
                raise RuntimeError(
                    f"Missing NLTK resource '{package}'. Run with --download-nltk to download missing resources."
                ) from error
            if not nltk.download(package, quiet=True):
                raise RuntimeError(f"Could not download NLTK resource '{package}'.")
            check()


def read_dataset(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = ("project_id", "requirement", "label")
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError(f"Missing required columns in {path.name}.")
        rows = list(reader)
    if not rows or any(None in row or any(row.get(key) is None for key in required) for row in rows):
        raise ValueError(f"Empty or malformed input: {path.name}.")
    for number, row in enumerate(rows, start=1):
        if not row["requirement"].strip() or not row["project_id"].strip():
            raise ValueError(f"Missing text or project ID in {path.name}, record {number}.")
        labels = [value.strip() for value in row["label"].split(",")]
        if not labels or any(re.fullmatch(r"[12](?:\.[1-9][0-9]*){0,2}", label) is None for label in labels):
            raise ValueError(f"Invalid label codes in {path.name}, record {number}.")
        if len(labels) != len(set(labels)) or any(other.startswith(code + ".") for code in labels for other in labels):
            raise ValueError(f"Redundant labels in {path.name}, record {number}; normalize taxonomy endpoints before preprocessing.")
    return rows


def preprocess_rows(rows, source_name):
    result = []
    for number, row in enumerate(rows, start=1):
        text = row["requirement"]
        processed = preprocess_pipeline(text)
        if not processed.strip():
            raise ValueError(f"Empty processed text in {source_name}, record {number}; no records were dropped.")
        labels = [value.strip() for value in row["label"].split(",")]
        result.append({
            "req_id": number, "project_id": row["project_id"], "requirement_text": text,
            "label": row["label"], "valid_labels": repr(labels),
            "word_count_before": count_words(text), "word_count_after": count_words(processed),
            "processed_text": processed,
        })
    return result


def apply_promise_decisions(rows):
    decisions = json.loads((ROOT / "promise_duplicate_decisions.json").read_text(encoding="utf-8-sig"))
    if not isinstance(decisions, list):
        raise ValueError("PROMISE duplicate decisions must be a list.")
    indexed = {row["req_id"]: row for row in rows}
    removed, retained = set(), set()
    for decision in decisions:
        keep, drop = decision["keep_id"], decision["remove_id"]
        if type(keep) is not int or type(drop) is not int or keep >= drop:
            raise ValueError("Each duplicate decision must retain the smaller integer ID.")
        if keep not in indexed or drop not in indexed or drop in removed:
            raise ValueError("Missing or repeated ID in PROMISE duplicate decisions.")
        if not isinstance(decision.get("reason"), str) or not decision["reason"].strip():
            raise ValueError("Each duplicate decision requires a reason.")
        first, second = indexed[keep], indexed[drop]
        if first["processed_text"] != second["processed_text"] or set(first["label"].split(",")) != set(second["label"].split(",")):
            raise ValueError(f"PROMISE records {keep} and {drop} are not duplicates with matching labels.")
        removed.add(drop)
        retained.add(keep)
    if removed & retained:
        raise ValueError("A retained PROMISE ID cannot also be removed.")
    return [row for row in rows if row["req_id"] not in removed]


def write_bytes(path, content):
    if not path.is_file() or path.read_bytes() != content:
        path.write_bytes(content)


def write_table(path, rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    write_bytes(path, buffer.getvalue().encode("utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download-nltk", action="store_true", help="Download the WordNet resource if missing.")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output")
    args = parser.parse_args()
    if args.output_dir.resolve().is_relative_to((ROOT / "input").resolve()):
        parser.error("Output must be outside input/")
    sources = [(name, output, read_dataset(ROOT / "input" / filename)) for name, filename, output in DATASETS]
    ensure_resources(args.download_nltk)
    processed = []
    for name, output, rows in sources:
        result = preprocess_rows(rows, name)
        if name == "PROMISE":
            result = apply_promise_decisions(result)
        processed.append((name, output, result))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, output, rows in processed:
        write_table(args.output_dir / output, rows)
        print(f"{name}: {len(rows)} requirements; {len({row['project_id'] for row in rows})} projects")
    print(f"Output: {args.output_dir}")


if __name__ == "__main__":
    main()
