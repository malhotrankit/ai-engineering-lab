"""Run the eval on the practice questions (real database, Gemini).

Run from the repo root:
    PYTHONPATH=src python -m ai_engineering_lab.run_eval
"""

import os
from pathlib import Path

import openai
import psycopg
from dotenv import load_dotenv
from google import genai
import json
import subprocess


from ai_engineering_lab.eval_metrics import has_all_facts, is_hit, is_answer_correct
from ai_engineering_lab.golden_set import load_golden_set
from ai_engineering_lab.retrieval import embed, search, EMBED_MODEL
from ai_engineering_lab.ask import MAX_DISTANCE, ask

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
GOLDEN_SET_PATH = REPO_ROOT / "evals" / "golden_set.json"
K = 5
RUN_PATH = REPO_ROOT / "evals" / "runs" / "search_run.json"


def current_commit() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def main() -> None:
    load_dotenv(REPO_ROOT / ".env")
    embedding_client = genai.Client()
    golden_questions = load_golden_set(GOLDEN_SET_PATH)
    openai_client = openai.OpenAI(
        api_key=os.environ["OPENROUTER_API_KEY"],
        base_url=os.environ["OPENROUTER_BASE_URL"],
        max_retries=3,
        timeout=30,
    )
    setup = {
        "k": K,
        "embed_model": EMBED_MODEL,
        "max_distance": MAX_DISTANCE,
        "git_commit": current_commit(),
    }
    with psycopg.connect(os.environ["DATABASE_URL"]) as db_connection:
        hits = 0
        facts_covered = 0
        results = []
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
                results.append(
                    {
                        "id": question.id,
                        "is_hit": is_hit(rows, question.expected_sources),
                        "has_all_facts": has_all_facts(rows, question.expected_facts),
                        "rows": rows,
                    }
                )
        correct_answers = 0
        for question in golden_questions:
            if question.split == "practice":
                ask_result = ask(
                    embedding_client,
                    openai_client,
                    db_connection,
                    question.question,
                    question.ticker,
                    os.environ["OPENROUTER_MODEL"],
                    K,
                    question.fiscal_year,
                    question.fiscal_quarter,
                )
                answer_correct = is_answer_correct(ask_result, question)
                if answer_correct:
                    correct_answers += 1
                print(
                    f"Question_id : {question.id}\n "
                    f"reason: {ask_result.reason}\n "
                    f"answer: {ask_result.answer}\n "
                    f"is_answer_correct: {answer_correct}"
                )
        print(f"count: {correct_answers}")
        print(f"is_hit: {hits}, has_all_facts: {facts_covered}")
        RUN_PATH.parent.mkdir(exist_ok=True)
        RUN_PATH.write_text(
            json.dumps(
                {"setup": setup, "results": results}, indent=2, ensure_ascii=False
            )
        )


if __name__ == "__main__":
    main()
