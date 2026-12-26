"""Unit tests for the eval metrics. No database, no Gemini, no DeepSeek."""

from ai_engineering_lab.ask_models import AskResult
from ai_engineering_lab.golden_set import ExpectedSource, GoldenQuestion
from ai_engineering_lab.eval_metrics import (
    count_real_quotes,
    failure_cause,
    has_all_facts,
    is_answer_correct,
    is_hit,
)


def make_result_row(page, quarter, year=2026):
    """One row as search() returns it, with only the fields a hit needs."""
    return {"fiscal_year": year, "fiscal_quarter": quarter, "page_number": page}


# The answer is on page 4 or page 9 of the Q3 2026 filing
EXPECTED_SOURCES = [
    ExpectedSource(fiscal_year=2026, fiscal_quarter=3, page=4),
    ExpectedSource(fiscal_year=2026, fiscal_quarter=3, page=9),
]

RIGHT_PAGE_IN_LAST_ROW = [
    make_result_row(page=23, quarter=3),
    make_result_row(page=12, quarter=3),
    make_result_row(page=9, quarter=3),
]
WRONG_PAGES = [make_result_row(page=23, quarter=3), make_result_row(page=12, quarter=3)]
RIGHT_PAGE_WRONG_QUARTER = [make_result_row(page=9, quarter=2)]
RIGHT_PAGE_WRONG_YEAR = [make_result_row(page=9, quarter=3, year=2025)]
NO_ROWS = []


def test_right_page_in_last_row_is_a_hit():
    assert is_hit(RIGHT_PAGE_IN_LAST_ROW, EXPECTED_SOURCES) is True


def test_wrong_pages_are_not_a_hit():
    assert is_hit(WRONG_PAGES, EXPECTED_SOURCES) is False


def test_right_page_wrong_quarter_is_not_a_hit():
    assert is_hit(RIGHT_PAGE_WRONG_QUARTER, EXPECTED_SOURCES) is False


def test_right_page_wrong_year_is_not_a_hit():
    assert is_hit(RIGHT_PAGE_WRONG_YEAR, EXPECTED_SOURCES) is False


def test_no_rows_is_not_a_hit():
    assert is_hit(NO_ROWS, EXPECTED_SOURCES) is False


# --- Fact coverage: is every expected fact in the text of the rows? ---

IPHONE_FACTS = ["56,994", "54,252"]  # iPhone net sales, one number per quarter

BOTH_FACTS_IN_DIFFERENT_ROWS = [
    {"content": "Apple's products include smartphones and computers."},
    {"content": "iPhone net sales were 56,994."},
    {"content": "iPhone net sales were 54,252."},
]
ONE_FACT_MISSING = [
    {"content": "iPhone net sales were 56,994."},
    {"content": "Services net sales grew."},
]
RIGHT_PAGE_WRONG_TEXT = [{"content": "Net sales by product, in millions:"}]

SAME_FACT_TWICE = [
    {"content": "iPhone net sales were 56,994."},
    {"content": "iPhone: 56,994, Mac: 8,000."},
]


def test_facts_in_different_rows_are_all_found():
    assert has_all_facts(BOTH_FACTS_IN_DIFFERENT_ROWS, IPHONE_FACTS) is True


def test_one_missing_fact_is_not_enough():
    assert has_all_facts(ONE_FACT_MISSING, IPHONE_FACTS) is False


def test_right_page_with_wrong_text_has_no_facts():
    assert has_all_facts(RIGHT_PAGE_WRONG_TEXT, IPHONE_FACTS) is False


def test_same_fact_twice_counts_once():
    assert has_all_facts(SAME_FACT_TWICE, IPHONE_FACTS) is False


# --- Is the final answer of ask() correct? ---


def make_question(expected_reason, expected_facts):
    """A golden question with only the two expected values we need here."""
    return GoldenQuestion(
        id="test_question",
        question="Any question",
        ticker="AAPL",
        fiscal_year=2026,
        fiscal_quarter=3,
        expected_reason=expected_reason,
        expected_facts=expected_facts,
        expected_sources=[],
        split="practice",
    )


def make_ask_result(reason, answer):
    """What ask() returns; answerable is True only for the reason "ok"."""
    return AskResult(answer=answer, answerable=reason == "ok", reason=reason)


ASSETS_QUESTION = make_question("ok", ["383,266"])
WEATHER_QUESTION = make_question("off_topic", [])

RIGHT_NUMBER = make_ask_result("ok", "Total assets were $383,266 million.")
WRONG_NUMBER = make_ask_result("ok", "Total assets were $359,241 million.")
NOT_IN_FILINGS = make_ask_result("insufficient_context", "We couldn't find it.")
REFUSED_AS_OFF_TOPIC = make_ask_result("off_topic", "Please ask about the filings.")
WEATHER_ANSWERED = make_ask_result("ok", "It will rain in Berlin.")


def test_right_number_is_correct():
    assert is_answer_correct(RIGHT_NUMBER, ASSETS_QUESTION) is True


def test_wrong_number_is_not_correct():
    assert is_answer_correct(WRONG_NUMBER, ASSETS_QUESTION) is False


def test_refusing_a_good_question_is_not_correct():
    assert is_answer_correct(NOT_IN_FILINGS, ASSETS_QUESTION) is False


def test_refusing_the_weather_is_correct():
    assert is_answer_correct(REFUSED_AS_OFF_TOPIC, WEATHER_QUESTION) is True


def test_answering_the_weather_is_not_correct():
    assert is_answer_correct(WEATHER_ANSWERED, WEATHER_QUESTION) is False


# --- Who is to blame for a wrong answer: search or the LLM? ---


def test_correct_answer_has_no_failure_cause():
    # The answer is correct, although the number was not in the rows
    assert failure_cause(True, False) is None


def test_number_not_in_rows_blames_search():
    # The answer is wrong, and the number was not in the rows
    assert failure_cause(False, False) == "search"


def test_number_in_rows_blames_the_llm():
    # The answer is wrong, although the number was in the rows
    assert failure_cause(False, True) == "LLM"


def test_answering_the_weather_blames_search():
    # The answer is wrong, and there were no numbers to look for (facts is None)
    assert failure_cause(False, None) == "search"


# --- How many of the LLM's quotes are real? ---

QUOTE_ROWS = [
    {"content": "iPhone net sales were 54,252."},  # source 1
    {"content": "Mac net sales were 8,000."},  # source 2
    {"content": "Greater China net sales were 18,816."},  # source 3
]

QUOTE_FROM_LAST_ROW = [{"source": 3, "quote": "Greater China net sales"}]
SAME_TEXT_IN_EVERY_ROW = [{"source": 1, "quote": "net sales were"}]
REAL_TEXT_WRONG_SOURCE = [{"source": 1, "quote": "Mac net sales"}]
SOURCE_DOES_NOT_EXIST = [{"source": 9, "quote": "Mac net sales"}]


def test_quote_from_last_row_is_real():
    # Sources start at 1, so source 3 of 3 is the last row
    assert count_real_quotes(QUOTE_FROM_LAST_ROW, QUOTE_ROWS) == 1


def test_text_in_every_row_counts_once():
    # One quote, although its text is in all three rows
    assert count_real_quotes(SAME_TEXT_IN_EVERY_ROW, QUOTE_ROWS) == 1


def test_real_text_with_wrong_source_is_not_real():
    # The text is in row 2, but the LLM says source 1
    assert count_real_quotes(REAL_TEXT_WRONG_SOURCE, QUOTE_ROWS) == 0


def test_source_that_does_not_exist_is_not_real():
    # There are only 3 rows, and nothing should crash
    assert count_real_quotes(SOURCE_DOES_NOT_EXIST, QUOTE_ROWS) == 0
