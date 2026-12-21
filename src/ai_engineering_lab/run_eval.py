"""Run the eval on the practice questions (real database, Gemini).

Run from the repo root:
    PYTHONPATH=src python -m ai_engineering_lab.run_eval
"""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from google import genai

from ai_engineering_lab.eval_metrics import has_all_facts, is_hit
from ai_engineering_lab.golden_set import load_golden_set
from ai_engineering_lab.retrieval import embed, search

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
GOLDEN_SET_PATH = REPO_ROOT / "evals" / "golden_set.json"
K = 5


def main() -> None:
    load_dotenv(REPO_ROOT / ".env")
    embedding_client = genai.Client()
    golden_questions = load_golden_set(GOLDEN_SET_PATH)

    with psycopg.connect(os.environ["DATABASE_URL"]) as db_connection:
        hits = 0
        facts_covered = 0
        for question in golden_questions:
            if question.split == "practice" and len(question.expected_sources) > 0:
                vector = embed(embedding_client, question.question)
                rows = search(
                    conn=db_connection,
                    vector=vector,
                    ticker=question.ticker,
                    fiscal_year=question.fiscal_year,
                    fiscal_quarter=question.fiscal_quarter,
                    k=K,
                )
                if is_hit(rows, question.expected_sources):
                    hits += 1
                    print(f"Question_id = {question.id} : is_hit is True")
                else:
                    print(f"Question_id = {question.id} : is_hit is False")
                if has_all_facts(rows, question.expected_facts):
                    facts_covered += 1
                    print(f"Question_id = {question.id} : has_all_facts is True")
                else:
                    print(f"Question_id = {question.id} : has_all_facts is False")
        print(f"is_hit: {hits}, has_all_facts: {facts_covered}")


if __name__ == "__main__":
    main()
