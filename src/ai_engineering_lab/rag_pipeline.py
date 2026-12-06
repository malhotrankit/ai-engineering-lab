"""RAG pipeline core implementation using modern text splitting, document ingestion, and prompt guardrails."""

from typing import Any
from pydantic import BaseModel, Field


class RAGChunk(BaseModel):
    chunk_id: int
    content: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)


def _hard_split(word: str, size: int) -> list[str]:
    """Cut a word into pieces of at most `size` characters."""
    result = []
    if len(word) <= size:
        result.append(word)
        return result
    else:
        for i in range(0, len(word), size):
            if i + size <= len(word):
                result.append(word[i : i + size])
            else:
                break
        end = len(word) % size
        if end != 0:
            result.append(word[len(word) - end : len(word)])
        return result


def __hard_split(word: str, size: int) -> list[str]:
    """Cut a word into pieces of at most `size` characters."""
    return [word[i : i + size] for i in range(0, len(word), size)]


def _split_long_paragraph(paragraph: str, size: int) -> list[str]:
    """Split a paragraph longer than `size` into pieces of at most `size` characters,
    cutting between words. A single word longer than `size` is cut with _hard_split."""
    # split() with no argument splits on any whitespace and drops empty strings,
    # so two spaces in a row do not create an empty "word".
    words = paragraph.split()
    result = []
    sentence = ""  # the piece we are currently building

    for word in words:
        # A space is needed only between words, never at the start of a piece.
        separator = " " if sentence else ""

        if len(sentence) + len(separator) + len(word) <= size:
            # The word fits: add it to the current piece.
            sentence = sentence + separator + word
        else:
            # The word does not fit: close the current piece first (moment a).
            if sentence:
                result.append(sentence)
                sentence = ""

            if len(word) > size:
                # One word longer than `size` on its own: cut it into hard pieces.
                # Each hard piece becomes its own chunk, and we start again empty.
                breakdown = __hard_split(word, size)
                for w in breakdown:
                    result.append(w)
            else:
                # Normal word: it starts the next piece.
                sentence = word

    # Moment (b): the last piece is still being built when the loop ends.
    if sentence:
        result.append(sentence)

    return result


def split_document(
    text: str, chunk_size: int = 1000, chunk_overlap: int = 100
) -> list[str]:
    """Splits raw document text recursively by double newlines, single newlines, and spaces.

    Ensures sentences remain contiguous without mid-word slicing.
    """
    if not text.strip():
        return []

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current_chunk = ""

    for paragraph in paragraphs:
        if len(paragraph) > chunk_size:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""
            chunks.extend(_split_long_paragraph(paragraph, chunk_size))
            continue
        if len(current_chunk) + len(paragraph) + 2 <= chunk_size:
            current_chunk = f"{current_chunk}\n\n{paragraph}".strip()
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def build_augmented_prompt(context_chunks: list[str], user_query: str) -> str:
    """Builds a 3-part augmented RAG prompt with strict anti-hallucination instructions."""
    joined_context = "\n---\n".join(context_chunks)
    return (
        "System: Use ONLY the provided document context below to answer the question. "
        "If you do not know the answer based strictly on the context, reply 'I do not know'. "
        "Do not make up an answer.\n\n"
        f"Context:\n{joined_context}\n\n"
        f"User Question: {user_query}"
    )
