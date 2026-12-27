"""Run the eval on the practice questions (real database, Gemini).

Run from the repo root, with a name for the run:
    PYTHONPATH=src python -m ai_engineering_lab.run_eval baseline_1
"""

import os
from pathlib import Path

import openai
import psycopg
from dotenv import load_dotenv
from google import genai
import json
import subprocess
import sys

from ai_engineering_lab.eval_metrics import (
    count_real_quotes,
    has_all_facts,
    is_hit,
    is_answer_correct,
    failure_cause,
)
from ai_engineering_lab.golden_set import load_golden_set
from ai_engineering_lab.retrieval import EMBED_MODEL
from ai_engineering_lab.ask import MAX_DISTANCE, ask

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
GOLDEN_SET_PATH = REPO_ROOT / "evals" / "golden_set.json"
K = 5
RUN_PATH = REPO_ROOT / "evals" / "runs"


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
    run_name = f"{sys.argv[1]}_eval_run.json"
    run_path = RUN_PATH / run_name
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
        "llm_model": os.environ["OPENROUTER_MODEL"],
    }
    with psycopg.connect(os.environ["DATABASE_URL"]) as db_connection:
        hits = 0
        facts_covered = 0
        correct_answers = 0
        total_real_quotes = 0
        total_quotes_sent = 0
        answers = []
        for question in golden_questions:
            if question.split == "practice":
                trace = {}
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
                    trace=trace,
                )
                rows = trace["rows"]
                hit = None
                facts = None
                real_quotes = None
                quotes_sent = None
                if trace["llm_answer"] is not None:
                    citations = trace["llm_answer"]["citations"]
                    real_quotes = count_real_quotes(citations, rows)
                    quotes_sent = len(citations)
                    total_real_quotes += real_quotes
                    total_quotes_sent += quotes_sent
                if len(question.expected_sources) > 0:
                    hit = is_hit(rows, question.expected_sources)
                    facts = has_all_facts(rows, question.expected_facts)
                    if hit:
                        hits += 1
                    if facts:
                        facts_covered += 1
                answer_correct = is_answer_correct(ask_result, question)
                cause = failure_cause(answer_correct, facts)
                if answer_correct:
                    correct_answers += 1
                print(
                    f"Question_id : {question.id}\n "
                    f"reason: {ask_result.reason}\n "
                    f"answer: {ask_result.answer}\n "
                    f"is_answer_correct: {answer_correct}"
                )
                answers.append(
                    {
                        "id": question.id,
                        "is_answer_correct": answer_correct,
                        "reason": ask_result.reason,
                        "answer": ask_result.answer,
                        "llm_answer": trace.get("llm_answer"),
                        "is_hit": hit,
                        "has_all_facts": facts,
                        "rows": rows,
                        "failure_cause": cause,
                        "real_quotes": real_quotes,
                        "quotes_sent": quotes_sent,
                    }
                )
        print(
            f"{'id':<26} {'hit':<6} {'facts':<6} {'correct':<8} "
            f"{'quotes':<7} {'cause':<6}"
        )
        for answer in answers:
            print(
                f"{answer['id']:<26} "
                f"{str(answer['is_hit']):<6} "
                f"{str(answer['has_all_facts']):<6} "
                f"{str(answer['is_answer_correct']):<8} "
                f"{str(answer['real_quotes']):<7} "
                f"{str(answer['failure_cause']):<6}"
            )
        print(f"count: {correct_answers}")
        print(f"is_hit: {hits}, has_all_facts: {facts_covered}")
        print(f"real quotes: {total_real_quotes} of {total_quotes_sent}")
        RUN_PATH.parent.mkdir(exist_ok=True)
        run_path.write_text(
            json.dumps(
                {"setup": setup, "results": answers}, indent=2, ensure_ascii=False
            )
        )


if __name__ == "__main__":
    main()
