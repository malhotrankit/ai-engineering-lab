"""Unit tests for ask(). No database, no Gemini, no DeepSeek."""

import httpx
import openai

from ai_engineering_lab.ask import (
    FIXED_MESSAGES,
    MAX_DISTANCE,
    ask,
    LLMAnswer,
    LLMCitation,
    source_label,
    build_prompt,
)
from types import SimpleNamespace


def make_fake_llm(content):
    message = SimpleNamespace(content=content)
    choices = [SimpleNamespace(message=message)]
    response = SimpleNamespace(choices=choices)

    def create(**kwargs):  # **kwargs = accept any named arguments
        return response

    completions = SimpleNamespace(create=create)
    chat = SimpleNamespace(completions=completions)
    return SimpleNamespace(chat=chat)


def make_row(page, quarter, content):
    return {
        "ticker": "AAPL",
        "filing_type": "10-Q",
        "fiscal_year": 2026,
        "fiscal_quarter": quarter,
        "page_number": page,
        "distance": 0.20,
        "content": content,
    }


def make_broken_llm():
    def create(**kwargs):
        # the error needs to know which request failed, so we give it a fake one
        request = httpx.Request("POST", "http://fake-llm")
        error = openai.APIConnectionError(request=request)
        raise error

    completions = SimpleNamespace(create=create)
    chat = SimpleNamespace(completions=completions)
    return SimpleNamespace(chat=chat)


def test_no_rows_returns_no_documents(monkeypatch):
    # Arrange: replace the two functions that need the network
    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", lambda *args, **kwargs: [])

    # Act
    result = ask(
        embedding_client=None,
        openai_client=None,
        db_connection=None,
        question="What were the net sales?",
        ticker="AAPL",
        model="fake-model",
    )

    # Assert
    assert result.reason == "no_documents"
    assert result.answerable is False
    assert result.answer == FIXED_MESSAGES["no_documents"]
    assert result.citations == []


def test_far_distance_returns_off_topic(monkeypatch):
    # Arrange: every row is at or beyond the off-topic cutoff
    rows = [{"distance": MAX_DISTANCE + 0.1}, {"distance": MAX_DISTANCE + 0.2}]
    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", lambda *args, **kwargs: rows)

    # Act
    result = ask(
        embedding_client=None,
        openai_client=None,
        db_connection=None,
        question="What is the weather in Berlin tomorrow?",
        ticker="AAPL",
        model="fake-model",
    )

    # Assert
    assert result.reason == "off_topic"
    assert result.answerable is False
    assert result.answer == FIXED_MESSAGES["off_topic"]
    assert result.citations == []


def test_good_answer_returns_citations(monkeypatch):
    # Arrange: 5 rows, and an LLM that cites the first and the last one
    rows = [
        make_row(page=9, quarter=3, content="Total net sales were 109,417."),
        make_row(page=4, quarter=3, content="Products and services."),
        make_row(page=18, quarter=3, content="Gross margin."),
        make_row(page=23, quarter=3, content="Legal proceedings."),
        make_row(page=12, quarter=2, content="Net sales in the second quarter."),
    ]
    llm_answer = LLMAnswer(
        answer="Net sales were $109,417 million.",
        answerable=True,
        citations=[
            LLMCitation(source=1, quote="Total net sales were 109,417."),
            LLMCitation(source=5, quote="Net sales in the second quarter."),
        ],
    )
    fake_llm = make_fake_llm(llm_answer.model_dump_json())
    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", lambda *args, **kwargs: rows)

    # Act
    result = ask(
        embedding_client=None,
        openai_client=fake_llm,
        db_connection=None,
        question="What were the net sales?",
        ticker="AAPL",
        model="fake-model",
    )

    # Assert
    pages = [citation.page for citation in result.citations]
    quarters = [citation.fiscal_quarter for citation in result.citations]

    assert result.reason == "ok"
    assert result.answerable is True
    assert result.answer == "Net sales were $109,417 million."
    # source 1 is rows[0] (page 9, Q3), source 5 is rows[4] (page 12, Q2)
    assert pages == [9, 12]
    assert quarters == [3, 2]


def test_bad_citations_are_dropped(monkeypatch):
    # Arrange: 5 rows, and an LLM that cites the first and the last one
    rows = [
        make_row(page=9, quarter=3, content="Total net sales were 109,417."),
        make_row(page=4, quarter=3, content="Products and services."),
        make_row(page=18, quarter=3, content="Gross margin."),
        make_row(page=23, quarter=3, content="Legal proceedings."),
        make_row(page=12, quarter=2, content="Net sales in the second quarter."),
    ]
    llm_answer = LLMAnswer(
        answer="Net sales were $109,417 million.",
        answerable=True,
        citations=[
            # good: this text is in row 1
            LLMCitation(source=1, quote="Total net sales were 109,417."),
            # bad: there are only 5 sources
            LLMCitation(source=9, quote="Total net sales were 109,417."),
            # bad: row 2 doesn't contain this text
            LLMCitation(source=2, quote="Net sales doubled."),
        ],
    )
    fake_llm = make_fake_llm(llm_answer.model_dump_json())
    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", lambda *args, **kwargs: rows)

    # Act
    result = ask(
        embedding_client=None,
        openai_client=fake_llm,
        db_connection=None,
        question="What were the net sales?",
        ticker="AAPL",
        model="fake-model",
    )

    # Assert
    pages = [citation.page for citation in result.citations]
    quarters = [citation.fiscal_quarter for citation in result.citations]

    assert result.reason == "ok"
    assert result.answerable is True
    assert result.answer == "Net sales were $109,417 million."
    # source 1 is rows[0] (page 9, Q3), source 5 is rows[4] (page 12, Q2)
    assert pages == [9]
    assert quarters == [3]


def test_all_citations_bad_rejects_answer(monkeypatch):
    # Arrange: 5 rows, and an LLM that cites the first and the last one
    rows = [
        make_row(page=9, quarter=3, content="Total net sales were 109,417."),
        make_row(page=4, quarter=3, content="Products and services."),
        make_row(page=18, quarter=3, content="Gross margin."),
        make_row(page=23, quarter=3, content="Legal proceedings."),
        make_row(page=12, quarter=2, content="Net sales in the second quarter."),
    ]
    llm_answer = LLMAnswer(
        answer="Net sales were $109,417 million.",
        answerable=True,
        citations=[
            # bad: there are only 5 sources
            LLMCitation(source=9, quote="Total net sales were 109,417."),
            # bad: row 2 doesn't contain this text
            LLMCitation(source=2, quote="Net sales doubled."),
        ],
    )
    fake_llm = make_fake_llm(llm_answer.model_dump_json())
    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", lambda *args, **kwargs: rows)

    # Act
    result = ask(
        embedding_client=None,
        openai_client=fake_llm,
        db_connection=None,
        question="What were the net sales?",
        ticker="AAPL",
        model="fake-model",
    )

    assert result.reason == "llm_unavailable"
    assert result.answerable is False
    assert result.answer == FIXED_MESSAGES["llm_unavailable"]
    assert result.citations == []


def test_llm_refuses_returns_insufficient_context(monkeypatch):
    # Arrange: 5 rows, and an LLM that cites the first and the last one
    rows = [
        make_row(page=9, quarter=3, content="Total net sales were 109,417."),
        make_row(page=4, quarter=3, content="Products and services."),
        make_row(page=18, quarter=3, content="Gross margin."),
        make_row(page=23, quarter=3, content="Legal proceedings."),
        make_row(page=12, quarter=2, content="Net sales in the second quarter."),
    ]
    llm_answer = LLMAnswer(
        answer="Maybe 500,000 in 2027.",
        answerable=False,
        citations=[
            # bad: there are only 5 sources
            LLMCitation(source=9, quote="Total net sales were 109,417."),
            # bad: row 2 doesn't contain this text
            LLMCitation(source=2, quote="Net sales doubled."),
        ],
    )
    fake_llm = make_fake_llm(llm_answer.model_dump_json())
    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", lambda *args, **kwargs: rows)

    # Act
    result = ask(
        embedding_client=None,
        openai_client=fake_llm,
        db_connection=None,
        question="What will net sales be in 2027?",
        ticker="AAPL",
        model="fake-model",
    )

    assert result.reason == "insufficient_context"
    assert result.answerable is False
    assert result.answer == FIXED_MESSAGES["insufficient_context"]
    assert result.citations == []


def test_server_down_returns_llm_unavailable(monkeypatch):
    # Arrange: 5 good rows, but the LLM server can't be reached
    rows = [
        make_row(page=9, quarter=3, content="Total net sales were 109,417."),
        make_row(page=4, quarter=3, content="Products and services."),
        make_row(page=18, quarter=3, content="Gross margin."),
        make_row(page=23, quarter=3, content="Legal proceedings."),
        make_row(page=12, quarter=2, content="Net sales in the second quarter."),
    ]
    fake_llm = make_broken_llm()
    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", lambda *args, **kwargs: rows)

    # Act
    result = ask(
        embedding_client=None,
        openai_client=fake_llm,
        db_connection=None,
        question="What will net sales be in 2027?",
        ticker="AAPL",
        model="fake-model",
    )

    # Assert
    assert result.reason == "llm_unavailable"
    assert result.answerable is False
    assert result.answer == FIXED_MESSAGES["llm_unavailable"]
    assert result.citations == []


def test_broken_json_returns_llm_unavailable(monkeypatch):
    # Arrange: 1 good row, but the LLM replies with text instead of JSON
    rows = [make_row(page=9, quarter=3, content="Total net sales were 109,417.")]
    fake_llm = make_fake_llm("Sorry, the net sales were 109,417.")
    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", lambda *args, **kwargs: rows)

    # Act
    result = ask(
        embedding_client=None,
        openai_client=fake_llm,
        db_connection=None,
        question="What were the net sales?",
        ticker="AAPL",
        model="fake-model",
    )

    # Assert
    assert result.reason == "llm_unavailable"
    assert result.answerable is False
    assert result.answer == FIXED_MESSAGES["llm_unavailable"]
    assert result.citations == []


def test_empty_reply_returns_llm_unavailable(monkeypatch):
    # Arrange: 1 good row, but the LLM's reply has no content at all
    rows = [make_row(page=9, quarter=3, content="Total net sales were 109,417.")]
    fake_llm = make_fake_llm(None)
    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", lambda *args, **kwargs: rows)

    # Act
    result = ask(
        embedding_client=None,
        openai_client=fake_llm,
        db_connection=None,
        question="What were the net sales?",
        ticker="AAPL",
        model="fake-model",
    )

    # Assert
    assert result.reason == "llm_unavailable"
    assert result.answerable is False
    assert result.answer == FIXED_MESSAGES["llm_unavailable"]
    assert result.citations == []


def test_period_is_passed_to_search(monkeypatch):

    notebook = []

    def fake_search(*args, **kwargs) -> list[dict]:
        notebook.append(kwargs)
        return []

    monkeypatch.setattr("ai_engineering_lab.ask.embed", lambda client, question: [0.0])
    monkeypatch.setattr("ai_engineering_lab.ask.search", fake_search)

    # Act
    ask(
        embedding_client=None,
        openai_client=None,
        db_connection=None,
        question="What were the net sales?",
        ticker="AAPL",
        model="fake-model",
        fiscal_year=2026,
        fiscal_quarter=2,
    )

    assert notebook[0] == {"fiscal_quarter": 2, "fiscal_year": 2026}


def test_source_label_with_quarter():
    row = {"filing_type": "10-Q", "fiscal_year": "2026", "fiscal_quarter": 3}
    result = source_label(row)

    assert result == "(10-Q Q3 FY2026)"


def test_source_label_without_quarter():
    row = {"filing_type": "10-K", "fiscal_year": "2026", "fiscal_quarter": None}
    result = source_label(row)

    assert result == "(10-K FY2026)"


def test_prompt_shows_period_of_each_source():
    content_1 = "Total net sales were 111,184."
    content_2 = "Total net sales were 109,417."
    rows = [
        make_row(page=9, quarter=2, content=content_1),
        make_row(page=9, quarter=3, content=content_2),
    ]
    final_prompt = build_prompt("What were the net sales?", rows)
    assert source_label(rows[0]) in final_prompt
    assert source_label(rows[1]) in final_prompt
