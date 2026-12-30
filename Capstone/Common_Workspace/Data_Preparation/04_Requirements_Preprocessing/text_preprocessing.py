"""Normalize and lemmatize requirements without stopword removal or domain tags."""

import re
from nltk.stem import WordNetLemmatizer

ENABLE_LEMMATIZE = True
LEMMATIZATION_EXCEPTIONS = frozenset({"as", "has", "was", "does", "us", "its"})
lemmatizer = WordNetLemmatizer()


def count_words(text: str) -> int:
    return len(text.split()) if isinstance(text, str) else 0


def normalize_base(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[^a-z0-9%\-\s_/x]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


REPLACEMENTS = [
    (r"\buser interface(s)?\b", "user_interface"),
    (r"\bsystem interface(s)?\b", "system_interface"),
    (r"\bhardware interface(s)?\b", "hardware_interface"),
    (r"\bsoftware interface(s)?\b", "software_interface"),
    (r"\bcommunication interface(s)?\b", "communication_interface"),
    (r"\bfault tolerance\b", "fault_tolerance"),
    (r"\btime behaviour\b", "time_behavior"),
    (r"\bresource utilisation\b", "resource_utilization"),
    (r"\bnon repudiation\b", "non_repudiation"),
    (r"\bbehaviour\b", "behavior"),
    (r"\butilisation\b", "utilization"),
    (r"\bauthorisation\b", "authorization"),
    (r"\bauthorised\b", "authorized"),
    (r"\bapi(s)?\b", "api application_programming_interface"),
    (r"\bgui\b", "gui graphical_user_interface"),
    (r"\bdb\b", "database"),
    (r"\bsql\b", "structured_query_language"),
    (r"\bhttp(s)?\b", "hypertext_transfer_protocol"),
]


def normalize_domain_terms(text: str) -> str:
    for pat, rep in REPLACEMENTS:
        text = re.sub(pat, rep, text)
    return text


def normalize_units(text: str) -> str:
    text = re.sub(r"(\d+)\s*[xX]\s*(\d+)", r"\1x\2", text)
    text = re.sub(r"\b(\d+)\s*(sec|secs|second|seconds)\b", r"\1_seconds", text)
    text = re.sub(r"\b(\d+)\s*(ms|msec|millisecond|milliseconds)\b", r"\1_ms", text)
    text = re.sub(r"\b(\d+)\s*(%|percent)\b", r"\1_percent", text)
    text = re.sub(r"\b(\d+)\s*(users?|requests?|connections?)\b", r"\1_\2", text)
    text = re.sub(r"\b(\d+)\s*(by|\*)\s*(\d+)\b", r"\1x\3", text)
    return text


BOILERPLATE_PATTERNS = [
    r"\bthe system shall ensure that\b",
    r"\bthe system must ensure that\b",
    r"\bit is required that\b",
    r"\bthis requirement states that\b",
    r"\bthe product shall be designed to\b",
]


def remove_boilerplate(text: str) -> str:
    for pat in BOILERPLATE_PATTERNS:
        text = re.sub(pat, " ", text)
    return re.sub(r"\s+", " ", text).strip()


def lemmatize_text(text: str) -> str:
    toks = text.split()
    return " ".join(t if t in LEMMATIZATION_EXCEPTIONS else lemmatizer.lemmatize(t) for t in toks)


def preprocess_pipeline(text: str) -> str:
    text = normalize_base(text)
    text = normalize_domain_terms(text)
    text = normalize_units(text)
    text = remove_boilerplate(text)
    if ENABLE_LEMMATIZE:
        text = lemmatize_text(text)
    return text
