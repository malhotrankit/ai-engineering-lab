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
