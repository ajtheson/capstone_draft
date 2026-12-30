"""Fixed text views and separate distance indicators for split comparisons."""

from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from typing import Iterable, List, Mapping, Sequence

TOKEN_PATTERN = re.compile(r"(?u)\b\w\w+\b")
FILTER_TOKENS = frozenset({"the", "a", "an", "when", "if", "then", "while", "shall"})


def normalize_space(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    return " ".join(value.strip().split())


def vocabulary_tokens(value: str) -> List[str]:
    """Return the fixed filtered token view for OOV and TF-IDF."""
    normalized = normalize_space(value).lower()
    return [token for token in TOKEN_PATTERN.findall(normalized) if token not in FILTER_TOKENS]


def sbert_text(value: str) -> str:
    """Keep the full requirement for the SBERT distance view."""
    return normalize_space(value)


def oov_statistics(reference_token_rows: Iterable[Sequence[str]],
                   target_token_rows: Iterable[Sequence[str]]) -> dict[str, float | int | None]:
    """Return token-level OOV counts relative to the supplied reference."""
    reference_rows = list(reference_token_rows)
    target_rows = list(target_token_rows)
    vocabulary = {token for row in reference_rows for token in row}
    total = sum(len(row) for row in target_rows)
    unseen = sum(1 for row in target_rows for token in row if token not in vocabulary)
    return {
        "unseen_tokens": unseen,
        "target_tokens": total,
        "rate": (unseen / total) if total else None,
    }


def token_rows(texts: Iterable[str]) -> List[List[str]]:
    return [vocabulary_tokens(text) for text in texts]


def cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float | None:
    if len(left) != len(right):
        raise ValueError("Cosine vectors must have the same dimension.")
    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if not left_norm or not right_norm:
        return None
    return sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)


class TfidfCentroid:
    """A small deterministic TF-IDF implementation for this fixed protocol.

    IDF is fitted on reference requirements only. Each requirement uses
    sublinear TF, smooth IDF and L2 normalization; the centroid is the
    unweighted mean of normalized requirement vectors.
    """

    def __init__(self) -> None:
        self.vocabulary: dict[str, int] = {}
        self.idf: List[float] = []

    def fit(self, rows: Iterable[Sequence[str]]) -> "TfidfCentroid":
        rows = list(rows)
        document_frequency = Counter()
        for row in rows:
            document_frequency.update(set(row))
        terms = sorted(document_frequency)
        self.vocabulary = {term: index for index, term in enumerate(terms)}
        document_count = len(rows)
        self.idf = [
            math.log((1 + document_count) / (1 + document_frequency[term])) + 1.0
            for term in terms
        ]
        return self

    def transform(self, rows: Iterable[Sequence[str]]) -> List[List[float]]:
        vectors: List[List[float]] = []
        dimension = len(self.vocabulary)
        for row in rows:
            counts = Counter(token for token in row if token in self.vocabulary)
            vector = [0.0] * dimension
            for token, count in counts.items():
                index = self.vocabulary[token]
                vector[index] = (1.0 + math.log(count)) * self.idf[index]
            norm = math.sqrt(sum(value * value for value in vector))
            if norm:
                vector = [value / norm for value in vector]
            vectors.append(vector)
        return vectors

    def centroid_from_rows(self, rows: Iterable[Sequence[str]]) -> dict[int, float]:
        """Build a sparse centroid without allocating a dense matrix per row."""
        rows = list(rows)
        sums: Counter[int] = Counter()
        for row in rows:
            counts = Counter(token for token in row if token in self.vocabulary)
            weighted = {
                self.vocabulary[token]: (1.0 + math.log(count)) * self.idf[self.vocabulary[token]]
                for token, count in counts.items()
            }
            norm = math.sqrt(sum(value * value for value in weighted.values()))
            if not norm:
                continue
            for index, value in weighted.items():
                sums[index] += value / norm
        if rows:
            return {index: value / len(rows) for index, value in sums.items()}
        return {}

    @staticmethod
    def sparse_cosine(left: Mapping[int, float], right: Mapping[int, float]) -> float | None:
        if not left or not right:
            return None
        dot = sum(value * right.get(index, 0.0) for index, value in left.items())
        left_norm = math.sqrt(sum(value * value for value in left.values()))
        right_norm = math.sqrt(sum(value * value for value in right.values()))
        if not left_norm or not right_norm:
            return None
        return dot / (left_norm * right_norm)

    @staticmethod
    def centroid(vectors: Iterable[Sequence[float]]) -> List[float]:
        vectors = list(vectors)
        if not vectors:
            return []
        result = [0.0] * len(vectors[0])
        for vector in vectors:
            for index, value in enumerate(vector):
                result[index] += value
        return [value / len(vectors) for value in result]

    def cosine_between(self, reference_rows: Iterable[Sequence[str]],
                       target_rows: Iterable[Sequence[str]]) -> float | None:
        return self.sparse_cosine(self.centroid_from_rows(reference_rows),
                                  self.centroid_from_rows(target_rows))


class SbertEncoder:
    """Optional frozen SBERT encoder used only when the dependency is installed."""

    def __init__(self, model_name: str, max_seq_length: int = 384,
                 batch_size: int = 32, device: str = "cpu",
                 local_files_only: bool = True) -> None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as error:
            raise RuntimeError(
                "SBERT requires sentence-transformers and its model dependencies. "
                "Install them before running the SBERT measurement, or use --skip-sbert."
            ) from error
        self.model = SentenceTransformer(model_name, device=device, local_files_only=local_files_only)
        self.model.max_seq_length = max_seq_length
        self.model.eval()
        self.model.requires_grad_(False)
        self.model.tokenizer.truncation_side = "right"
        self.max_seq_length = max_seq_length
        self.batch_size = batch_size

    def encode(self, texts: Sequence[str]) -> tuple[List[List[float]], int]:
        if not texts:
            return [], 0
        tokenizer = self.model.tokenizer
        untruncated = tokenizer(list(texts), truncation=False, add_special_tokens=True)["input_ids"]
        truncated_count = sum(len(ids) > self.max_seq_length for ids in untruncated)
        embeddings = self.model.encode(
            list(texts), batch_size=self.batch_size, show_progress_bar=False,
            normalize_embeddings=True, convert_to_numpy=True,
        )
        return [list(map(float, vector)) for vector in embeddings], truncated_count

    @staticmethod
    def centroid(vectors: Iterable[Sequence[float]]) -> List[float]:
        return TfidfCentroid.centroid(vectors)

    def cosine_between(self, reference_vectors: Sequence[Sequence[float]],
                       target_vectors: Sequence[Sequence[float]]) -> float | None:
        return cosine_similarity(self.centroid(reference_vectors), self.centroid(target_vectors))


def bernoulli_js_divergence(left: float, right: float) -> float:
    """Equal-mixture JS divergence between [p, 1-p] and [q, 1-q].

    Zero-probability terms contribute zero; no smoothing or clipping of the
    input probabilities is used. This returns divergence, not its square root.
    """
    if any(not math.isfinite(p) or not 0 <= p <= 1 for p in (left, right)):
        raise ValueError("Recorded-label rates must be finite and within [0, 1].")
    terms = []
    for p, q in ((left, right), (1 - left, 1 - right)):
        midpoint = (p + q) / 2
        if p:
            terms.append(0.5 * p * math.log2(p / midpoint))
        if q:
            terms.append(0.5 * q * math.log2(q / midpoint))
    result = math.fsum(terms)
    if not -1e-12 <= result <= 1 + 1e-12:
        raise ArithmeticError("JS divergence outside [0, 1].")
    return min(1.0, max(0.0, result))

