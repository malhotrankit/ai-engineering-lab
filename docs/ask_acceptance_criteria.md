# /ask acceptance criteria (draft, Sat 12 Dec 2026)

Each criterion must become at least one unit test (fake LLM + fake search).

## 1. Traceability
*Given* `ask()` returns an answer (not "not found"), *then*:
- the response is JSON with an `answer` field and a `citations` list containing **at least 1** citation;
- each citation has `ticker`, `filing_type`, `fiscal_year`, `fiscal_quarter`, `page` and a short `quote`;
- each `quote` is a substring of one of the **chunks retrieved for this question**, and its `page` matches that chunk's `page_number`.

## 2. Off-topic guard
*Given* the best (top-1) retrieved distance is > 0.35, *when* `ask()` runs, *then* it returns "Not found in the filing" with an empty citation list, and the LLM is called **0 times**.
(0.35 is provisional; recalibrate on the golden set in week 3.)

## 3. Grounding
*Given* the guard passes but the retrieved chunks don't contain the answer (e.g. "What is Apple's 2027 revenue guidance?"), *then*:
- the response has the same JSON shape as always, with `answerable: false`, a fixed message such as "The filing doesn't contain enough information to answer this", and an empty `citations` list;
- the answer states no figures or claims about the asked topic (proxy check: no numbers in the answer).

*Given* `answerable: true`, *then* criterion #1 applies: every claim is backed by a verified quote.

Note: a fake-LLM unit test checks only the plumbing. Whether the real LLM refuses goes into the golden set as an expected refusal.

## 4. Failures
Every response carries `reason`: `ok` | `off_topic` | `no_documents` | `insufficient_context` | `llm_unavailable`.
When `answerable: false`, the server puts the fixed message in `answer`; the LLM's own text never leaves the server.

- *Given* no chunks are retrieved (empty DB), *then* `answerable: false`, `reason: no_documents`, empty `citations`, and the LLM is called **0 times**.
- *Given* the LLM returns 429, a timeout or a 5xx, *then* `ask()` retries up to **3** times with exponential backoff plus jitter (honouring `Retry-After` if present). If all retries fail, `/ask` returns **HTTP 503** with `reason: llm_unavailable` and a clear message, and never hangs or crashes.
- *Given* the LLM returns 400, 401 or 403 (a client error: bad request or bad key), *then* there is **no retry**; the error is logged and `/ask` returns a clear error immediately.
- Test with a fake LLM that fails N times, then succeeds: assert the call count and the final result.

## 5. Quality target (offline eval, run before each change ships)
- Golden set: **10-15 questions**, each with its known correct page(s), plus the expected-refusal questions (weather, 2027 guidance).
- **hit@5 >= 80%** across the answerable questions.
- Expected-refusal questions refuse **100%** of the time, each run **3 times**.
- If below target: do not ship. Debug retrieval first (chunk size/overlap, k, threshold, hybrid BM25 + dense), re-run, and compare against the previous score.
