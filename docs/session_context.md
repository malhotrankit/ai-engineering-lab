# AI Engineering Session Context

Last reviewed: 6 October 2026 (plan v4.2 sequence revision after the Codex-to-Claude handoff; Sprint A exercise unchanged)

## Current source of truth

- Learning mode: project-driven, approved 12 September 2026; supersedes all earlier course-first restrictions.
- Current focus: Sprint A, first learner-owned chunking exercise in the existing financial-document project. The chunking/source-metadata lesson and failing exercise checks are prepared; learner implementation is pending.
- Certificate goal: complete the full IBM certificate. Courses 1-2 complete; Course 3 incomplete with video-led study paused; remaining courses have no newly verified completions.
- Exact next action: the learner updates `split_document` so an oversized paragraph is split on word boundaries where possible and an indivisible word is hard-split, with `chunk_overlap=0`. Pass the two new focused tests, then submit the implementation for review. Do not implement overlap or source metadata in this exercise. After it passes review: overlap on the next engineering-track day, and the six-question mathematics diagnostic on the next quant-track day (plan v4.2).
- Work method: notes -> learner attempt -> targeted docs/hints -> tests -> explanation -> changed requirement. One task at a time; related reading and project work are combined.
- Check/repair the development environment before running exercise tests if needed. Do not read secret values.
- Employee-search and food labs remain pending optional gap practice; they no longer block project work. Course-required assessments must still be verified and completed.
- Project status: learning prototype, not production-ready.
- Domain direction: the learner explicitly selected quant research as the overall goal. Plans v4.1/v4.2 make mathematical/statistical depth, financial modeling, paper replication, and independent research required core work. AI and software engineering support research. The earlier provisional research-engineering direction is superseded; do not reopen the researcher/developer/trader choice.
- Time budget: learner reports 1-2 hours/day. The earlier 220-360-hour estimate covered an engineering project with introductory research, not the broader quant-research curriculum now selected. Re-estimate the total after the mathematics diagnostic and ten observed study sessions; certificate requirements remain separate work.

## What is actually implemented

### Main package

- Pydantic `Document`, `FinancialMetric`, and `EarningsExtraction` models.
- Validators for required text, URLs, optional guidance, and risk cleanup.
- Fake extraction scenarios for valid, malformed, and fabricated evidence.
- A substring-based `verify_evidence` check.
- Direct Gemini structured output using a Pydantic response schema.
- A basic paragraph splitter and augmented prompt builder.
- Unit tests for models, fake extraction, and current RAG utilities.
- A substantial interview-ready lesson at `docs/learning_notes/01_chunking_and_source_metadata.md` and two learner-exercise checks for oversized paragraph handling. The new checks intentionally fail until the learner implements the exercise.
- Plan v4.2 and `docs/quant_finance_curriculum_design.md` specify future quant-research work, mathematics gates, experiment contracts, targeted sources, and interview prompts. These are design artifacts, not completed quantitative study or implementation.
- Ruff/pytest CI configuration.

### Course/revision artifacts

- Courses 1 and 2 completed; Course 3 started on 8 August 2026.
- Learner-provided ten-course Coursera curriculum captured in `coursera_notes/certificate_curriculum.md` with exact titles, durations, and advertised learning outcomes.
- A 15-page diagram-first ChromaDB mental-model guide consolidates architecture, filtering, similarity search, HNSW, deployment corrections, and recall checks in editable Markdown and a verified PDF.
- The local ChromaDB similarity-search lab has all nine TODOs implemented and passes every dependency-free fast check; real integration and eight review-question answers remain.
- A second unsolved, gap-focused employee-search lab covers structured-row document design, exact metadata retrieval, combined semantic/filter search, record updates, and previewed deletion through eight sequential TODOs.
- A third unsolved, gap-focused food recommendation/RAG lab covers hard dietary constraints, filter-then-rank retrieval, auditable context construction, evidence-bounded generation, citation validation, and deterministic fallback through nine sequential TODOs.
- The “How Vector Databases Power RAG” video has been reviewed and its vector-database/application boundary is recorded in the durable notes; the employee-search lab remains at TODO 1 as available gap practice.
- LangChain and LlamaIndex practice scripts and cheat sheets.
- Course 2 scratch challenges and dual-framework reference code.
- Course 6 has not started.

### Repository credential safety

- Real API keys remain in ignored local `.env` files; `.env` and `coursera_notes/.env` are not tracked.
- `scripts/check_secrets.py` scans tracked and unignored files without printing suspected values.
- Repository pre-commit and pre-push hooks run the scanner through `.githooks`.
- GitHub Actions runs the same scan before dependency installation, linting, and tests.
- `AGENTS.md` requires every future practice lab, commit, and push to use environment variables and pass the secret scan.

## What is not yet implemented

- No embedding model or vector index in the main package.
- No real query-time retrieval, hybrid search, reranking, or citation pipeline in `src/`.
- No versioned evaluation dataset or automated retrieval/generation metrics.
- No FastAPI service, background ingestion, Postgres/pgvector, or Redis integration.
- No model-provider abstraction, systematic timeouts/retries, or concurrency controls.
- No LangGraph state machine, production agent loop, or MCP server/client.
- No application traces/metrics, threat model, red-team suite, Docker release, or cloud deployment.
- No point-in-time financial dataset, market-data integration, quantitative risk library, predictive model, or backtest. No demonstrated trading edge or brokerage integration.
- The learner's mathematics baseline, eventual asset-class/research-style focus, and suitable licensed historical market-data source are not yet established. The overall quant-research direction is confirmed. Remaining choices do not block the current chunking exercise; assess them at the relevant later gate.

## Known limitations to fix first

1. `split_document` accepts `chunk_overlap` but does not use it, and a long paragraph can exceed `chunk_size`.
2. `verify_evidence` proves only verbatim presence. It can still accept a quote that does not support the claimed value, unit, period, or company.
3. The direct model call is coupled to Gemini and currently lacks explicit timeout/retry/error mapping.
4. Course RAG scripts demonstrate frameworks, but they do not make the main application a RAG system.
5. Setup and dependency claims must be revalidated from a clean environment before the README promises reproducibility. During the 8 August audit, `.venv/bin/pytest` was absent and the bundled document runtime did not include pytest, so the application suite could not be rerun in this session.
6. The ignored `.venv` now has the pinned application requirements and can run the suite, but it contains a pre-existing extra `langgraph-sdk` dependency that conflicts with the pinned `websockets==16.1`. This is not a verified clean environment.

## Learning sequence and certificate checkpoints

- Sequence (plan v4.2, 6 October 2026): A-core -> Q1 -> Q-R1 -> A-provenance -> Q2 -> Q3 -> B -> R -> C -> D -> E -> F. Engineering and quant tracks alternate by day or week, never within one session; after A-core the quant track is primary.
- A-core: oversized paragraph -> overlap -> stable IDs/source metadata -> embeddings/persistent index -> ranked retrieval -> 15-question retrieval evaluation on `sample_data/`. Then reconcile Course 3 requirements. The mathematics diagnostic is taken on quant-track days during A-core.
- Q1: returns, compounding, drawdown, and probability basics on toy data.
- Q-R1: first small replication with Kenneth French Data Library factors (summary statistics, simple factor regression, subperiod check, one-page note). Personal research use only; raw files are not committed.
- A-provenance: timestamp/availability fields, versioned source manifest, amendments, filing ingestion, and SEC XBRL structured facts.
- Q2-Q3: point-in-time dataset with XBRL facts as the primary feature source -> baseline and chronological experiment -> research memo. No live trading.
- Sprint B: hybrid retrieval, reranking, citations and evals after Q3; reconcile Course 4. Move an item earlier only for a Course 4 assessment or a measured research need.
- Sprint R: required research depth -> mathematical/statistical models -> market data, factors and portfolio research -> paper replication -> independent extension and research defence. Not started; sequential small tasks in the same repository. Research evidence takes priority over later service/framework polish.
- Sprint C: FastAPI, provider boundaries, reliability and tracing.
- Sprint D: safe tools and budgets; reconcile Course 6.
- Sprint E: state/recovery/approvals where justified; reconcile Course 7.
- Sprint F: read-only MCP, security and deployment; reconcile Course 9.
- Package portfolio and practise interviews; finish deferred Course 5/8 requirements and Course 10 capstone for the certificate. Reuse the project only where assessment permits.
- Each feature begins with substantial interview-ready notes under `docs/learning_notes/`, following `coursera_notes/lab_guidelines.md`. Version 4.2 of the plan and its quant-finance companion contain resource links, learning gates, and exit criteria.

## Planning history

- Earlier v2.2/v2.3 routes required Course 3 completion before project work. The learner explicitly replaced that preference on 12 September because videos were boring and independent application was difficult.
- The project-driven update changes guidance only. Existing course and implementation accomplishments remain unchanged. Older next-action entries below are historical.
- On 12 September the learner requested deep integration of a quant-finance Reddit guide into the existing curriculum. Adopted role-specific preparation and active quantitative practice, checked key claims against primary sources, and omitted unsupported rankings/score thresholds. Existing AI/backend scope and full-certificate goal are preserved.
- 6 October 2026: project moved from Codex to Claude. Claude reviewed v4.1 and, with the learner's approval, issued v4.2: same direction, standards, coaching rules and certificate goal; Sprint A split into A-core and A-provenance; mathematics diagnostic moved into A-core; Q1 and a first factor-data replication (Q-R1) moved ahead of Sprint B; XBRL facts made the primary first-experiment feature source; C-F sized to certificate and research need; planning overhead capped and session logging required.

## Durable mental models

- A schema proves shape and types, not truth.
- Retrieval makes relevant context available; it does not force the model to use it correctly.
- A citation is useful only if it is stable, accessible, and actually supports the answer.
- Evaluate retrieval and generation separately before tuning the whole pipeline.
- The model proposes actions; application code validates authorization and executes them.
- Prefer a deterministic workflow when the steps are known.
- Evals, traces, and failure handling turn a demo into credible engineering evidence.

## Session history

- 12 July: Python/Pydantic baseline, tests, formatting, and CI foundations.
- 16 July: fake extraction scenarios, schema failure tests, and evidence-substring validation.
- 17 July: live Gemini structured extraction and environment-variable key handling.
- 27 July: Course 2 completed; LangChain/LlamaIndex course labs and notes added.
- 5 August: Course 1-2 revision resumed after a one-week break.
- 7 August: Course 2 revision challenges completed; key audit and Git hygiene improved; master notes compiled.
- 8 August: full curriculum/repository/job-readiness audit completed. Plan reordered around the current Week 4 checkpoint; notes corrected to remove unsupported production claims.
- 8 August correction: Course 6 had not started. The learner confirmed a strict sequential preference: one complete course block, followed by one dedicated project sprint, never both simultaneously.
- 8 August: Course 3 started as the sole active learning block; the first focus is vector databases and Chroma architecture.
- 8 August: created an unsolved, dependency-free Course 3 challenge for L2 distance, dot product, normalization, cosine similarity, ranking, and retrieval edge cases.
- 8 August: the learner implemented all seven manual similarity-search functions; every automated correctness and edge-case check passed, with conceptual review answers still pending.
- 8 August: completed the lab cleanup by reusing math helpers, removing duplicated cosine logic, and resolving the remaining formatting issues.
- 8 August: completed the manual similarity-search lab, including implementation, automated verification, edge cases, ranking, and seven conceptual review answers.
- 9 August: reviewed Chroma metadata and document filtering, clarified literal filtering versus semantic ranking, and adopted a long-term recall format for future course notes.
- 9 August: reviewed Chroma similarity search and HNSW, separating embedding quality, metric choice, ANN index recall, filtering, and deployment-specific index behavior.
- 9 August: generated and visually verified a 15-page ChromaDB revision PDF combining the architecture video and two readings with plain-language analogies, diagrams, examples, failure diagnosis, and self-checks.
- 10 August: recreated the online grocery similarity-search lab locally as an unsolved, sequentially checked ChromaDB exercise; the first learner action is `build_ids`.
- 16 August: implemented all nine local ChromaDB similarity-search TODOs and passed the complete fast checker; real-model integration and eight review answers remain pending while Course 3 continues.
- 16 August: audited the downloaded IBM employee-search lab, removed repetition and misleading claims, and created an eight-TODO local practice lab focused on structured retrieval, combined filters, updates, and safe deletion.
- 16 August: reviewed the “How Vector Databases Power RAG” video and recorded the offline/online RAG flow, vector-database responsibilities, outside-the-database tasks, and retrieval failure boundaries; paused the employee lab to continue the course.
- 12 September: created the Sprint A chunking/source-metadata lesson, repaired the ignored test environment enough to verify the 18-test pre-exercise baseline, and added two intentionally failing checks for the first learner-owned oversized-paragraph exercise.
- 12 September: integrated quant finance into plan v4.0 and a detailed curriculum companion; added a future Sprint Q, financial timing/data contracts, baselines, research-bias checks, and role-specific extensions. No learner exercise was implemented and no course completion changed.
- 12 September: learner clarified that the overall direction is quant research. Plan v4.1 promotes deeper mathematics, financial modeling, replication, and independent research to mandatory Sprint R. AI/service work is supporting infrastructure. The next-chat prompt must use this confirmed direction; the current chunking exercise remains pending.

- 6 October: Codex-to-Claude handoff audit (18 passed, 2 intentional exercise failures) and plan v4.2 sequence revision. No learner exercise was implemented and no course completion changed.
