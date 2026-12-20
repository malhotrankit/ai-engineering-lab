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
    conn: psycopg.Connection,
    vector: list[float],
    ticker: str,
    k: int = 5,
    fiscal_year: int | None = None,
    fiscal_quarter: int | None = None,
) -> list[dict]:
    with conn.cursor(row_factory=dict_row) as cur:
        rows_as_dictionary = cur.execute(
            """SELECT 
        d.ticker, 
        d.filing_type, 
        d.fiscal_year, 
        d.fiscal_quarter, 
        c.page_number,
        c.embedding <=> %(vector)s::vector        AS distance,
        c.content, 
        c.chunk_index
        FROM chunks c
            JOIN documents d ON d.id = c.document_id
        WHERE d.ticker = %(ticker)s AND (%(fiscal_year)s::int IS NULL OR d.fiscal_year = %(fiscal_year)s)
            AND (%(fiscal_quarter)s::int IS NULL OR d.fiscal_quarter = %(fiscal_quarter)s)
            ORDER BY distance
            LIMIT %(k)s
          """,
            {
                "vector": vector,
                "ticker": ticker,
                "k": k,
                "fiscal_year": fiscal_year,
                "fiscal_quarter": fiscal_quarter,
            },
        ).fetchall()
        return rows_as_dictionary
