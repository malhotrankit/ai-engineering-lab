"""Unit tests for the eval metrics. No database, no Gemini, no DeepSeek."""

from ai_engineering_lab.ask_models import AskResult
from ai_engineering_lab.golden_set import ExpectedSource, GoldenQuestion
from ai_engineering_lab.eval_metrics import is_hit, has_all_facts, is_answer_correct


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
