import psycopg
from google import genai
from google.genai import types
from psycopg.rows import dict_row

EMBED_MODEL = "gemini-embedding-2"
EMBED_DIMS = 768


def embed(client: genai.Client, question: str) -> list[float]:
    embedding = client.models.embed_content(
        model=EMBED_MODEL,
        contents=[types.Content(parts=[types.Part(text=question)])],
        config=types.EmbedContentConfig(output_dimensionality=EMBED_DIMS),
    )
    return embedding.embeddings[0].values


def search(
    conn: psycopg.Connection, vector: list[float], ticker: str, k=5
) -> list[dict]:
    with conn.cursor(row_factory=dict_row) as cur:
        rows_as_dictionary = cur.execute(
            """SELECT 
        d.ticker, 
        d.filing_type, 
        d.fiscal_year, 
        d.fiscal_quarter, 
        c.page_number,
        c.embedding <=> %s::vector        AS distance,
        c.content, 
        c.chunk_index
        FROM chunks c
            JOIN documents d ON d.id = c.document_id
        WHERE d.ticker = %s and d.fiscal_year = 2026 and
            d.fiscal_quarter = 3
            ORDER BY distance
            LIMIT %s
          """,
            (vector, ticker, k),
        ).fetchall()
        return rows_as_dictionary
