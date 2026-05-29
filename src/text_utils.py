import math
import re
from collections import Counter


TOKEN_RE = re.compile(r"[A-Za-z0-9]+", re.UNICODE)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def estimate_tokens(text: str) -> int:
    return max(1, math.ceil(len(text) / 4))


def cosine_from_counters(a: Counter, b: Counter) -> float:
    # TODO(STAGE 1): Implement cosine similarity for sparse lexical vectors.
    if not a or not b:
        return 0.0

    overlap = set(a.keys()).intersection(b.keys())
    if not overlap:
        return 0.0

    numerator = sum(a[token] * b[token] for token in overlap)
    norm_a = math.sqrt(sum(value * value for value in a.values()))
    norm_b = math.sqrt(sum(value * value for value in b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return numerator / (norm_a * norm_b)


def chunk_text(text: str, chunk_size: int = 850, overlap: int = 120) -> list[str]:
    # TODO(STAGE 1): Split long documents into overlapping chunks.
    text = normalize_text(text)
    if not text:
        return []

    if chunk_size <= 0:
        chunk_size = 850
    if overlap < 0:
        overlap = 0
    if overlap >= chunk_size:
        overlap = max(0, chunk_size // 4)

    step = max(1, chunk_size - overlap)
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start += step

    return chunks
