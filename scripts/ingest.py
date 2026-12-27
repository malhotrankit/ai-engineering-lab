"""Load the sample filings into the database: read, chunk, embed, save.

Run from the repo root:
    PYTHONPATH=src python scripts/ingest.py
"""

import hashlib
import os
import time
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pypdf import PdfReader

from ai_engineering_lab.rag_pipeline import split_document
from ai_engineering_lab.retrieval import EMBED_DIMS, EMBED_MODEL

REPO_ROOT = Path(__file__).resolve().parent.parent
CHUNK_SIZE = 500
BATCH_SIZE = 100  # the Gemini free tier allows 100 texts per minute


def read_pdf(pdf_path: Path) -> list[tuple[int, str]]:
    """Return (page_number, text) for every page, starting at page 1."""
    reader = PdfReader(pdf_path)
    return [
        (page_number, page.extract_text())
        for page_number, page in enumerate(reader.pages, start=1)
    ]


def build_chunks(pages: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Return (page_number, chunk_text) for every chunk."""
    chunk_rows = []
    for page_number, text in pages:
        for chunk in split_document(text=text, chunk_size=CHUNK_SIZE):
            chunk_rows.append((page_number, chunk))
    return chunk_rows


def embed(client: genai.Client, texts: list[str]) -> list[list[float]]:
    # One Content per text: the SDK merges plain strings into a single embedding
    response = client.models.embed_content(
        model=EMBED_MODEL,
        contents=[types.Content(parts=[types.Part(text=text)]) for text in texts],
        config=types.EmbedContentConfig(output_dimensionality=EMBED_DIMS),
    )
    return [embedding.values for embedding in response.embeddings]


def embed_chunks(
    client: genai.Client, chunk_rows: list[tuple[int, str]]
) -> list[list[float]]:
    texts = [text for _, text in chunk_rows]
    vectors = []
    for start in range(0, len(texts), BATCH_SIZE):
        if start > 0:
            time.sleep(60)
        vectors.extend(embed(client, texts[start : start + BATCH_SIZE]))
    assert len(vectors) == len(chunk_rows), (
        f"expected {len(chunk_rows)} vectors, got {len(vectors)}"
    )
    return vectors


def insert_document(
    conn: psycopg.Connection,
    ticker: str,
    company_name: str,
    filing_type: str,
    fiscal_year: int,
    fiscal_quarter: int,
    file_hash: str,
) -> int:
    row = conn.execute(
        """
        INSERT INTO documents (ticker, company_name, filing_type,
            fiscal_year, fiscal_quarter, file_hash)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id
        """,
        (ticker, company_name, filing_type, fiscal_year, fiscal_quarter, file_hash),
    ).fetchone()
    return row[0]


def insert_chunks(
    conn: psycopg.Connection,
    doc_id: int,
    chunk_rows: list[tuple[int, str]],
    vectors: list[list[float]],
) -> None:
    for i, ((page_number, text), vector) in enumerate(
        zip(chunk_rows, vectors, strict=True)
    ):
        conn.execute(
            """
            INSERT INTO chunks (document_id, chunk_index, page_number, content, embedding)
            VALUES (%s, %s, %s, %s, %s::vector)
            """,
            (doc_id, i, page_number, text, vector),
        )


def ingest_filing(
    client: genai.Client,
    pdf_path: Path,
    ticker: str,
    company_name: str,
    filing_type: str,
    fiscal_year: int,
    fiscal_quarter: int,
) -> None:
    """Load one filing. A file that is already in the database is skipped."""
    file_hash = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        existing = conn.execute(
            "SELECT id FROM documents WHERE file_hash = %s", (file_hash,)
        ).fetchone()
    if existing is not None:
        print(f"{pdf_path.name}: already loaded, skipping")
        return

    chunk_rows = build_chunks(read_pdf(pdf_path))
    vectors = embed_chunks(client, chunk_rows)
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        doc_id = insert_document(
            conn,
            ticker,
            company_name,
            filing_type,
            fiscal_year,
            fiscal_quarter,
            file_hash,
        )
        insert_chunks(conn, doc_id, chunk_rows, vectors)
    print(f"{pdf_path.name}: {len(chunk_rows)} chunks, document id {doc_id}")


def main() -> None:
    load_dotenv(REPO_ROOT / ".env")
    client = genai.Client()
    sample_data = REPO_ROOT / "sample_data"
    ingest_filing(
        client,
        sample_data / "apple_10q_2026_q2.pdf",
        "AAPL",
        "Apple Inc.",
        "10-Q",
        2026,
        2,
    )
    ingest_filing(
        client, sample_data / "apple_10q.pdf", "AAPL", "Apple Inc.", "10-Q", 2026, 3
    )


if __name__ == "__main__":
    main()
