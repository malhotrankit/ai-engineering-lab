"""Unit tests for the eval metrics. No database, no Gemini, no DeepSeek."""

from ai_engineering_lab.golden_set import ExpectedSource
from ai_engineering_lab.eval_metrics import is_hit, has_all_facts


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
