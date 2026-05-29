import csv
import json
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from pypdf import PdfReader

from src.config import settings
from src.text_utils import chunk_text, cosine_from_counters, tokenize


@dataclass
class Chunk:
    chunk_id: str
    filename: str
    text: str
    tokens: list[str]


@dataclass
class RetrievedChunk:
    chunk_id: str
    filename: str
    text: str
    score: float


def read_pdf(path: Path) -> str:
    # TODO(STAGE 1): Use pypdf.PdfReader to extract text.
    reader = PdfReader(str(path))
    pages: list[str] = []
    for page in reader.pages:
        page_text = page.extract_text() or ""
        if page_text.strip():
            pages.append(page_text.strip())
    return "\n\n".join(pages)


def read_csv(path: Path) -> str:
    # TODO(STAGE 1): Read CSV rows and convert each row into searchable text.
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        lines: list[str] = []
        for row in reader:
            parts = [f"{key}: {value}" for key, value in row.items() if value not in (None, "")]
            if parts:
                lines.append(" | ".join(parts))
        return "\n".join(lines)


def read_json(path: Path) -> str:
    # This helper is provided; you may improve formatting if useful.
    return json.dumps(json.loads(path.read_text(encoding="utf-8")), ensure_ascii=False)


def read_document(path: Path) -> str:
    # TODO(STAGE 1): Route by suffix: pdf, csv, json, txt/md.
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return read_pdf(path)
    if suffix == ".csv":
        return read_csv(path)
    if suffix == ".json":
        return read_json(path)
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8")
    return ""


class LocalRetriever:
    def __init__(self, data_dir: Path | None = None, index_path: Path | None = None):
        self.data_dir = data_dir or settings.data_path
        self.index_path = index_path or settings.vector_path
        self.chunks: list[Chunk] = []

    def build(self) -> None:
        # TODO(STAGE 1): Load all local docs except gold_questions.csv, chunk, tokenize, and store chunks.
        self.chunks = []
        supported_suffixes = {".pdf", ".csv", ".json", ".txt", ".md"}
        for path in sorted(self.data_dir.glob("*")):
            if not path.is_file():
                continue
            if path.name == "gold_questions.csv":
                continue
            if path.suffix.lower() not in supported_suffixes:
                continue

            document_text = read_document(path)
            for index, piece in enumerate(chunk_text(document_text), start=1):
                tokens = tokenize(piece)
                if not tokens:
                    continue
                self.chunks.append(
                    Chunk(
                        chunk_id=f"{path.stem}_{index:03d}",
                        filename=path.name,
                        text=piece,
                        tokens=tokens,
                    )
                )

    def save(self) -> None:
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"chunks": [asdict(chunk) for chunk in self.chunks]}
        self.index_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(self) -> bool:
        if not self.index_path.exists():
            return False
        payload = json.loads(self.index_path.read_text(encoding="utf-8"))
        self.chunks = [Chunk(**item) for item in payload.get("chunks", [])]
        return True

    def ensure_loaded(self) -> None:
        loaded = self.load()
        if not loaded or not self.chunks:
            self.build()
            self.save()

    def search(self, query: str, top_k: int | None = None) -> list[RetrievedChunk]:
        self.ensure_loaded()
        query_tokens = tokenize(query)
        query_counter = Counter(query_tokens)
        # TODO(STAGE 1): Score chunks and return top_k RetrievedChunk objects.
        if not query_tokens:
            return []

        scored: list[RetrievedChunk] = []
        for chunk in self.chunks:
            chunk_counter = Counter(chunk.tokens)
            score = cosine_from_counters(query_counter, chunk_counter)
            if score <= 0:
                continue
            scored.append(
                RetrievedChunk(
                    chunk_id=chunk.chunk_id,
                    filename=chunk.filename,
                    text=chunk.text,
                    score=score,
                )
            )

        limit = top_k if top_k is not None else settings.top_k
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:limit]


def build_index() -> None:
    retriever = LocalRetriever()
    retriever.build()
    retriever.save()


if __name__ == "__main__":
    build_index()
    print(f"Index written to {settings.vector_path}")
