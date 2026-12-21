"""Unit tests for the eval metrics. No database, no Gemini, no DeepSeek."""

from ai_engineering_lab.golden_set import ExpectedSource
from ai_engineering_lab.eval_metrics import is_hit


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
