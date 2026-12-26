from ai_engineering_lab.ask_models import AskResult
from ai_engineering_lab.golden_set import ExpectedSource, GoldenQuestion


def is_hit(rows: list[dict], expected_sources: list[ExpectedSource]) -> bool:
    for row in rows:
        for source in expected_sources:
            if (
                row["fiscal_year"] == source.fiscal_year
                and row["fiscal_quarter"] == source.fiscal_quarter
                and row["page_number"] == source.page
            ):
                return True
    return False


def has_all_facts(rows: list[dict], expected_facts: list[str]) -> bool:
    facts_found = 0
    for expected_fact in expected_facts:
        found = 0
        for row in rows:
            if expected_fact in row["content"]:
                found = 1
        facts_found += found
    if facts_found == len(expected_facts):
        return True
    else:
        return False


def is_answer_correct(result: AskResult, question: GoldenQuestion) -> bool:
    if question.expected_reason != result.reason:
        return False
    facts_present = 0
    for fact in question.expected_facts:
        if fact in result.answer:
            facts_present += 1
    if facts_present == len(question.expected_facts):
        return True
    else:
        return False


def failure_cause(answer_correct: bool, facts: bool | None) -> str | None:
    if answer_correct:
        return None
    elif answer_correct is False and facts is True:
        return "LLM"
    elif answer_correct is False and facts is False:
        return "search"
    return "search"


def count_real_quotes(citations: list[dict], rows: list[dict]) -> int:
    correct_citations = 0
    for citation in citations:
        if citation["source"] <= len(rows):
            if citation["quote"] in rows[citation["source"] - 1]["content"]:
                correct_citations += 1
    return correct_citations
