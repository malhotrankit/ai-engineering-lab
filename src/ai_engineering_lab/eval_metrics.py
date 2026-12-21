from ai_engineering_lab.golden_set import ExpectedSource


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
