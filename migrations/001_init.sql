-- 001_init.sql
-- Schema for the filing-analyst RAG store: documents and their chunks with embeddings.

-- pgvector: installed once per database
CREATE EXTENSION IF NOT EXISTS vector;

-- One row per source filing (document-level facts live here once)
CREATE TABLE documents (
    id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ticker         TEXT        NOT NULL,
    company_name   TEXT        NOT NULL,
    filing_type    TEXT        NOT NULL CHECK (filing_type IN ('10-K', '10-Q', '8-K')),
    fiscal_year    INT         NOT NULL CHECK (fiscal_year BETWEEN 1990 AND 2100),
    fiscal_quarter INT                  CHECK (fiscal_quarter BETWEEN 1 AND 4),  -- NULL for annual reports
    source_url     TEXT,
    file_hash      TEXT        NOT NULL UNIQUE,                                  -- SHA-256 of the PDF; makes ingestion idempotent
    ingested_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- One row per chunk (chunk-level facts: text, page, position, embedding)
CREATE TABLE chunks (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id  BIGINT      NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index  INT         NOT NULL CHECK (chunk_index >= 0),
    page_number  INT         NOT NULL CHECK (page_number >= 1),
    content      TEXT        NOT NULL CHECK (btrim(content) <> ''),
    embedding    vector(768) NOT NULL,                                           -- Gemini embeddings at 768 dims (HNSW max is 2000)
    UNIQUE (document_id, chunk_index)
);

-- Approximate nearest-neighbour search; operator class must match the <=> (cosine) queries
CREATE INDEX chunks_embedding_hnsw_idx ON chunks USING hnsw (embedding vector_cosine_ops);

-- Foreign keys are not indexed automatically; needed for JOINs and ON DELETE CASCADE
CREATE INDEX chunks_document_id_idx ON chunks (document_id);