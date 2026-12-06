"""Unit tests for the RAG pipeline module."""

from ai_engineering_lab.rag_pipeline import split_document, build_augmented_prompt
from ai_engineering_lab.rag_pipeline import _hard_split, _split_long_paragraph


def test_split_document_empty():
    assert split_document("") == []
    assert split_document("   ") == []


def test_split_document_chunking():
    text = "Paragraph 1: Policy details.\n\nParagraph 2: Vehicle rules.\n\nParagraph 3: Safety guideline."
    chunks = split_document(text, chunk_size=40)
    assert len(chunks) >= 2
    assert "Paragraph 1: Policy details." in chunks[0]


def test_split_document_splits_oversized_paragraph_without_losing_words():
    text = (
        "Revenue increased while operating cash flow remained positive for the quarter."
    )

    chunks = split_document(text, chunk_size=24, chunk_overlap=0)

    assert all(0 < len(chunk) <= 24 for chunk in chunks)
    assert " ".join(" ".join(chunks).split()) == text


def test_split_document_hard_splits_one_word_larger_than_limit():
    text = "A" * 25

    chunks = split_document(text, chunk_size=10, chunk_overlap=0)

    assert chunks == ["A" * 10, "A" * 10, "A" * 5]


def test_build_augmented_prompt():
    chunks = ["Smoking is not permitted in company vehicles."]
    query = "Can I smoke in company vehicles?"
    prompt = build_augmented_prompt(chunks, query)

    assert "System: Use ONLY the provided document context" in prompt
    assert "Smoking is not permitted in company vehicles." in prompt
    assert "User Question: Can I smoke in company vehicles?" in prompt


def test_hard_split():
    assert _hard_split("A" * 25, 10) == ["A" * 10, "A" * 10, "A" * 5]
    assert _hard_split("ABC", 10) == ["ABC"]
    assert _hard_split("A" * 20, 10) == ["A" * 10, "A" * 10]
    assert _hard_split("ABCDEFGHIJKL", 5) == ["ABCDE", "FGHIJ", "KL"]


def test_split_long_paragraph():
    assert _split_long_paragraph("aa bb cc", 5) == ["aa bb", "cc"]
    assert _split_long_paragraph("aa bb cc", 100) == ["aa bb cc"]
    assert _split_long_paragraph("aa BBBBBBBBBBBB cc", 5) == [
        "aa",
        "BBBBB",
        "BBBBB",
        "BB",
        "cc",
    ]
