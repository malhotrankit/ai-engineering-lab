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
    """Split document text into chunks of at most `chunk_size` characters.

    Strategy: keep whole paragraphs together and pack as many as fit into one chunk.
    Only a paragraph that is too long on its own is cut, between words
    (see _split_long_paragraph).

    Note: `chunk_overlap` is accepted but NOT used yet; chunks do not overlap.
    """
    # Empty or whitespace-only text (e.g. a blank PDF page) gives no chunks.
    if not text.strip():
        return []

    # Step 1: cut the text into paragraphs.
    # A paragraph boundary is a blank line ("\n\n"). .strip() removes spaces and
    # newlines at both ends; "if p.strip()" drops paragraphs that are only whitespace.
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    chunks: list[str] = []  # the finished chunks we return
    current_chunk = ""  # the chunk we are filling right now

    # Step 2: go through the paragraphs and pack them into chunks.
    for paragraph in paragraphs:
        # Case A: this paragraph alone is bigger than a whole chunk.
        if len(paragraph) > chunk_size:
            # First close the chunk we were building, so it is not lost.
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""
            # Then cut the long paragraph between words into chunk-sized pieces.
            # extend (not append) adds each piece as its own chunk.
            chunks.extend(_split_long_paragraph(paragraph, chunk_size))
            continue  # go straight to the next paragraph

        # Case B: the paragraph still fits into the current chunk.
        # "+ 2" counts the "\n\n" we put between two paragraphs.
        if len(current_chunk) + len(paragraph) + 2 <= chunk_size:
            # Join with a blank line. .strip() removes the leading "\n\n"
            # that appears when current_chunk is still empty.
            current_chunk = f"{current_chunk}\n\n{paragraph}".strip()

        # Case C: it does not fit, so close the current chunk and
        # start a new one with this paragraph.
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = paragraph

    # Step 3: the last chunk is still "open" when the loop ends, so add it.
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
