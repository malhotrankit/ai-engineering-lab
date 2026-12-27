# Filing Analyst

[![CI](https://github.com/malhotrankit/ai-engineering-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/malhotrankit/ai-engineering-lab/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue)

**Ask a question about a company's SEC filings and get an answer with quotes and page numbers.** Every quote is checked against the filing before the user sees it. If the filings don't contain the answer, the API says so instead of guessing.

| Result | Baseline, 3 runs of 9 test questions |
|---|---|
| Correct answers, read by hand | 25 of 27 |
| Quotes that are word for word in the filing | 40 of 40 |
| Questions where search found all expected numbers | 8 of 8, in every run |

**Built with:** Python, FastAPI, PostgreSQL + pgvector, Gemini embeddings, DeepSeek (through OpenRouter), Pydantic, pytest, GitHub Actions

**Data:** Apple's 10-Q filings for Q2 and Q3 of fiscal 2026 (64 pages, 399 chunks)

[Example](#example) · [How it works](#how-it-works) · [Design decisions](#design-decisions) · [Evaluation](#evaluation) · [Known limits](#known-limits) · [Run it yourself](#run-it-yourself)

## Example

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "How much revenue did Apple make this quarter?", "ticker": "AAPL", "fiscal_year": 2026, "fiscal_quarter": 3}'
```

```json
{
  "answer": "Apple's total net sales were $109,417 million for the three months ended June 27, 2026 (Q3 FY2026).",
  "answerable": true,
  "reason": "ok",
  "citations": [
    {
      "ticker": "AAPL",
      "filing_type": "10-Q",
      "fiscal_year": 2026,
      "fiscal_quarter": 3,
      "page": 4,
      "quote": "Total net sales 109,417 94,036 364,357 313,695"
    }
  ]
}
```

## How it works

```mermaid
flowchart TD
    Q[Question] --> E[Embed the question]
    E --> S[Find the 5 closest chunks in pgvector]
    S -->|no chunks| R1[Refuse: no_documents]
    S -->|closest chunk too far away| R2[Refuse: off_topic]
    S --> L[Ask the LLM with numbered sources]
    L -->|call fails or reply is invalid| R3[llm_unavailable, HTTP 503]
    L -->|"the answer is not in the sources"| R4[Refuse: insufficient_context]
    L --> C[Check every quote against its source]
    C -->|no real quote left| R3
    C --> A[Answer with quotes and pages]
```

- **The cheap checks come first.** A question about the weather is refused by its vector distance, without an LLM call.
- **The LLM never names a page.** It returns only a source number and a quote. The code looks up the filing and the page, so a page number can't be invented.
- **Made-up quotes are dropped.** A quote must appear word for word in the source it names.

## Design decisions

| Decision | Why | Cost |
|---|---|---|
| Plain Python, no LangChain | Every step is visible and can be tested with a fake LLM | I write the retrieval and the prompt code myself |
| PostgreSQL + pgvector, no separate vector database | Vectors, pages and periods are in one place, so one SQL query can search and filter by quarter | A dedicated vector database may suit much larger data better |
| The code checks quotes, not a second LLM | It is exact, free and gives the same result every time | It proves that the quote exists, not that it supports the answer |
| The filing period is shown with every source | Both filings have the same tables on the same pages, so the quarters are easy to mix up | A slightly longer prompt |
| Fixed messages for refusals | The LLM's own text is never shown when it can't answer | Less specific messages |

## Evaluation

The golden set has 12 questions with known answers and pages: 9 for practice and 3 held out. It was frozen before the first run, and the held-out questions have not been used yet. To check that the evaluation can detect a worse system, I also ran it with one retrieved chunk instead of five.

| Metric | What it checks | Baseline, 3 runs (`K = 5`) | Broken on purpose (`K = 1`) |
|---|---|---|---|
| Page hit | Is an expected page among the retrieved chunks? | 8/8, 8/8, 8/8 | 8/8 |
| Fact coverage | Are all expected numbers in the retrieved chunks? | 8/8, 8/8, 8/8 | 3/8 |
| Correct answers, automatic | Right outcome, and all expected numbers in the answer? | 8/9, 9/9, 9/9 | 4/9 |
| Real quotes | Is each quote word for word in the source it names? | 14/14, 13/13, 13/13 | 5/5 |

The weather question has no expected page, so the first two metrics use 8 questions. Every run is saved in [`evals/runs`](evals/runs) with its settings, git commit, retrieved chunks and LLM answers.

### What I learned from it

1. **Page hit alone is misleading.** With one chunk, page hit stays at 8/8 while correct answers fall to 4/9. The chunk is from the right page, but often from the wrong part of it.
2. **One run is not enough.** Search returned the same chunks in all three runs, but the LLM's answers changed.
3. **Reading the answers still matters.** In run 3, one answer gives both iPhone numbers correctly and then says that the smaller one is higher. The automatic check counts it as correct. By hand, the three runs score 8/9, 9/9 and 8/9.

## Known limits

- **Small test:** 9 questions, one company, two filings, and only one question that should be refused.
- **The answer check looks only for numbers.** It accepts a wrong conclusion with the right numbers, and it rejects "sales rose 22%" when the two amounts are missing.
- **Fact coverage doesn't check the line.** For total assets, search finds the number only as "Total liabilities and shareholders' equity". The "Total assets" line is not retrieved.
- **A real quote is not proof.** The quote exists in the filing, but it may not support the answer.
- **Chunking is simple:** up to 500 characters, no overlap. Table headers can be cut off from their numbers.
- **Errors outside the LLM call:** if Gemini embeddings or the database fail, the API returns a plain HTTP 500.

## Next steps

1. Improve the chunking (table headers, overlap) and compare it with this baseline.
2. Check the conclusion of an answer, not only its numbers.
3. Run the evaluation in CI and add tracing.
4. Build an agent for questions that compare several quarters.

## Run it yourself

<details>
<summary>Setup, tests and evaluation</summary>

You need Python 3.12, Docker, a Gemini API key and an OpenRouter API key.

```bash
# 1. Install
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # then add your two API keys

# 2. Start PostgreSQL with pgvector and create the tables
#    (use the password from DATABASE_URL in your .env)
docker run -d --name pgvector \
  -e POSTGRES_USER=lab -e "POSTGRES_PASSWORD=<your-password>" -e POSTGRES_DB=filings \
  -p 5432:5432 -v pgvector_data:/var/lib/postgresql/data pgvector/pgvector:pg17
docker exec -i pgvector psql -U lab -d filings < migrations/001_init.sql

# 3. Load the two filings (waits between batches because of the Gemini free tier)
PYTHONPATH=src python scripts/ingest.py

# 4. Start the API
uvicorn ai_engineering_lab.api:app --app-dir src
```

Run the tests and the evaluation:

```bash
pytest -q                                                       # no network needed
PYTHONPATH=src python -m ai_engineering_lab.run_eval my_run     # needs the database and both keys
```

GitHub Actions runs a secret scan, Ruff and the tests on every push.

</details>

## Project structure

<details>
<summary>Folders and files</summary>

```
src/ai_engineering_lab/
  api.py             FastAPI endpoints: POST /ask, GET /health
  ask.py             the question flow: search, refuse, ask the LLM, check quotes
  ask_models.py      request and response models
  retrieval.py       embeddings and vector search
  rag_pipeline.py    chunking
  golden_set.py      loads and validates the golden set
  eval_metrics.py    the evaluation metrics
  run_eval.py        runs the evaluation and saves the results
scripts/ingest.py    loads a filing into the database
migrations/          database schema
evals/               golden set and saved runs
tests/               unit tests, with fakes instead of the network
docs/                acceptance criteria and notes
```

The repository also contains earlier work: typed extraction from earnings reports (`live_extractor.py`, `earnings_models.py`) and course notes (`coursera_notes/`).

</details>
