import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple


DOCUMENTS_DIR = Path(__file__).resolve().parent / "documents"
MAX_RESULTS = 3
DEFAULT_MAX_WORDS = 500
DEFAULT_OVERLAP_WORDS = 50
MIN_RELEVANCE_SCORE = 1.0

HEADING_PATTERN = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")
TOKEN_PATTERN = re.compile(r"\w+")
STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "can",
    "do",
    "does",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "this",
    "to",
    "what",
    "which",
    "with",
}


@dataclass(frozen=True)
class DocumentChunk:
    text: str
    source: str
    section: str
    score: float = 0.0

    @property
    def source_ref(self) -> str:
        return f"{self.source}: {self.section}"


def _paragraphs_with_sections(text: str)-> List[Tuple[str, str]]:
    paragraphs: list[tuple[str, str]] = []
    section = "Introduction"
    current_lines: list[str] = []

    def add_paragraph() -> None:
        if current_lines:
            paragraph = re.sub(r"\s+", " ", " ".join(current_lines)).strip()
            if paragraph:
                paragraphs.append((section, paragraph))
            current_lines.clear()

    for line in text.splitlines():
        heading = HEADING_PATTERN.match(line)
        if heading:
            add_paragraph()
            section = heading.group(1).strip()
        elif line.strip():
            current_lines.append(line.strip())
        else:
            add_paragraph()

    add_paragraph()
    return paragraphs


def _chunk_section(
    source: str,
    section: str,
    paragraphs: list[str],
    max_words: int,
    overlap_words: int,
) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []
    current_paragraphs: list[str] = []
    current_word_count = 0

    def add_current_chunk() -> None:
        if current_paragraphs:
            chunks.append(
                DocumentChunk(
                    text="\n\n".join(current_paragraphs),
                    source=source,
                    section=section,
                )
            )

    for paragraph in paragraphs:
        words = paragraph.split()

        if len(words) > max_words:
            add_current_chunk()
            current_paragraphs = []
            current_word_count = 0

            start = 0
            while start < len(words):
                end = min(start + max_words, len(words))
                chunks.append(
                    DocumentChunk(
                        text=" ".join(words[start:end]),
                        source=source,
                        section=section,
                    )
                )
                if end == len(words):
                    break
                start = end - overlap_words
            continue

        if current_word_count + len(words) > max_words:
            add_current_chunk()
            previous_words = "\n\n".join(current_paragraphs).split()
            overlap = previous_words[-overlap_words:] if overlap_words else []
            if len(overlap) + len(words) > max_words:
                overlap = []
            current_paragraphs = [" ".join(overlap)] if overlap else []
            current_word_count = len(overlap)

        current_paragraphs.append(paragraph)
        current_word_count += len(words)

    add_current_chunk()
    return chunks


def load_documents(
    documents_dir: str | Path = DOCUMENTS_DIR,
    max_words: int = DEFAULT_MAX_WORDS,
    overlap_words: int = DEFAULT_OVERLAP_WORDS,
) -> list[DocumentChunk]:
    """Load UTF-8 text/Markdown files and split them into sourced chunks."""
    if max_words < 1:
        raise ValueError("Maximum chunk size must be at least one word.")
    if overlap_words < 0 or overlap_words >= max_words:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    directory = Path(documents_dir)
    if not directory.is_dir():
        raise FileNotFoundError(f"Documents directory does not exist: {directory}")

    chunks: list[DocumentChunk] = []
    supported_extensions = {".md", ".txt"}
    for path in sorted(directory.rglob("*")):
        if (
            not path.is_file()
            or path.suffix.lower() not in supported_extensions
            or path.name.lower() == "readme.md"
        ):
            continue

        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            logging.warning("Skipping unreadable document %s: %s", path.name, error)
            continue

        paragraphs = _paragraphs_with_sections(text)
        if not paragraphs:
            logging.warning("Skipping empty document %s.", path.name)
            continue

        sections: dict[str, list[str]] = {}
        for section, paragraph in paragraphs:
            sections.setdefault(section, []).append(paragraph)

        source = path.relative_to(directory).as_posix()
        for section, section_paragraphs in sections.items():
            chunks.extend(
                _chunk_section(
                    source,
                    section,
                    section_paragraphs,
                    max_words,
                    overlap_words,
                )
            )

    return chunks


def _tokens(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


def search_documents(
    query: str,
    documents_dir: str | Path = DOCUMENTS_DIR,
    limit: int = MAX_RESULTS,
) -> list[DocumentChunk]:
    """Return up to three relevant chunks, ranked by keyword overlap."""
    if not isinstance(query, str):
        raise ValueError("Search query must be text.")
    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError("Result limit must be a positive integer.")
    if limit <= 0:
        return []

    query_terms = [
        token for token in _tokens(query) if token not in STOP_WORDS
    ]
    if not query_terms:
        return []

    chunks = load_documents(documents_dir)
    if not chunks:
        return []

    chunk_terms = [set(_tokens(chunk.text)) for chunk in chunks]
    document_frequency = {
        term: sum(term in terms for terms in chunk_terms)
        for term in set(query_terms)
    }

    ranked_chunks: list[DocumentChunk] = []
    query_phrase = " ".join(query_terms)
    for chunk, terms in zip(chunks, chunk_terms):
        matching_terms = set(query_terms) & terms
        if not matching_terms:
            continue

        score = sum(
            1.0 + 1.0 / document_frequency[term] for term in matching_terms
        )
        if len(query_terms) > 1 and query_phrase in " ".join(_tokens(chunk.text)):
            score += 1.0
        if score >= MIN_RELEVANCE_SCORE:
            ranked_chunks.append(
                DocumentChunk(
                    text=chunk.text,
                    source=chunk.source,
                    section=chunk.section,
                    score=score,
                )
            )

    ranked_chunks.sort(key=lambda chunk: (-chunk.score, chunk.source, chunk.section))
    return ranked_chunks[: min(limit, MAX_RESULTS)]
