# Week 0–1 — Production Python Baseline

## Why use a virtual environment?

A virtual environment creates an isolated set of Python packages for one project.
It prevents package versions from different projects from conflicting with each
other. It also makes the project reproducible because the needed dependencies
can be installed separately for this project.

## Parsing versus validation

Parsing means reading input and converting it into a usable Python value or
object. For example, JSON from an API can be parsed into Python data.

Validation checks whether that data follows the application's rules. For the
Document model, validation ensures that title and content are meaningful, the
page number is at least 1, and a supplied source URL uses HTTP or HTTPS.

## Why is a Pydantic model useful in an AI application?

AI applications receive data from sources that cannot be fully trusted, such as
user requests, PDF parsers, APIs, databases, and LLM responses. A Pydantic model
defines the expected structure and validates the data before the rest of the
application uses it. This catches invalid or incomplete data early.

## Unit test versus integration test

A unit test checks one small part of the system in isolation. For example, a
unit test can check that the Document model rejects a page number of 0.

An integration test checks whether multiple components work together. Later, an
integration test could check whether a FastAPI endpoint receives a document,
validates it with Pydantic, and stores it in a database.

## One failure case my Document model prevents

The Document model prevents invalid document data such as a whitespace-only
title, an empty content field, a page number of 0, or a malformed source URL.
Rejecting these values early stops bad data from entering later RAG or AI
processing steps.


## Session 2 — Date: 2026-07-12

### Completed

- Reviewed the full Pydantic `Document` model
- Understood its fields: title, content, page number, optional source URL, and metadata
- Understood custom validators for whitespace-only text and HTTP/HTTPS URLs
- Added `test_document_trims_title_and_content`
- Ran the test suite successfully: 6 tests passed
- Checked Ruff formatting successfully

### Concepts understood

- A URL is optional because documents can originate from local uploads or internal systems
- `default_factory=dict` creates a separate empty metadata dictionary for every Document object
- `Field(min_length=1)` checks string length; the custom validator trims whitespace and rejects text that has no meaningful characters

### Files changed

- `tests/test_models.py`
- `learning_log.md`
- `docs/session_context.md`

### Next step

Set up Git configuration if needed, create the first Git commit, then add GitHub Actions so tests and Ruff checks run automatically on every push.


## Session 2 Answers to Conceptual Questions

1. **Why must every extracted metric include an `evidence` field?**
The evidence field provides the exact source text from which the data was fetched, allowing us to verify the LLM's claim and ensure it isn't hallucinated.

2. **Why does a metric need both `value` and `unit`?**
A raw number isn't enough; the unit specifies whether the value is in millions, billions, percentages, or another currency, giving it necessary context.

3. **Why is `metrics` a list rather than a single `FinancialMetric`?**
Earnings reports contain multiple financial metrics (like Revenue, EPS, Gross Margin), not just one, so we need a list to capture all of them.

4. **Why may `guidance` be `None`, while `company` may not?**
Not all companies provide future guidance in every report, making it optional, whereas the company name is a fundamental requirement for the extraction to be valid.

## Session 4 — Date: 2026-07-17

### Completed
- Configured `.env` file securely and installed `google-genai` and `python-dotenv`.
- Built `live_extractor.py` to call the Gemini API using the new structured outputs feature.
- Passed our Pydantic `EarningsExtraction` schema directly into the `response_schema` config to force the LLM to return perfectly structured data.
- Tested the live API successfully against a sample Apple earnings report.

### Concepts understood
- **API Security:** API keys must be kept in `.env` files and ignored by Git to prevent massive accidental billing charges from leaked credentials.
- **Structured Outputs via API:** We can force modern LLMs to conform to Pydantic schemas natively through the API configuration, ensuring we get a clean object without manual string parsing.
- **The Grounding Reality:** Even with the live API enforcing the schema perfectly, the LLM can still hallucinate numbers that fit the structure. The deterministic `verify_evidence` function we wrote earlier remains mandatory to prove factual grounding!
- **Hallucinated Evidence:** The LLM can easily hallucinate the `evidence` string itself. Pydantic will accept the hallucinated string because it's technically a valid string. Our deterministic `verify_evidence` function is the only way to prove the LLM's quoted evidence actually exists in the original raw text.



## Session 3 — Date: 2026-07-16

### Completed

- Implemented a clean, simple, keyword-based `extract_earnings_fake` and `verify_evidence` in [fake_extractor.py](file:///Users/ankitmalhotra/Developer/ai-engineering-lab/src/ai_engineering_lab/fake_extractor.py).
- Created unit tests in [test_fake_extractor.py](file:///Users/ankitmalhotra/Developer/ai-engineering-lab/tests/test_fake_extractor.py) to cover:
  - Valid structured outputs that pass Pydantic validation and grounding checks.
  - Malformed structured outputs that fail Pydantic validation.
  - Ungrounded structured outputs that pass Pydantic validation but fail grounding checks.
- Formatted and linted files with Ruff.
- Ran test suite successfully (15 tests passed).

### Session 3 Answers to Conceptual Questions

1. **Why can Pydantic accept a fabricated claim?**
   Pydantic validates the data structure, field types, and constraints (e.g. string length, non-empty fields). It does not check if the content of the data matches the reality of the source text.

2. **What does a schema prove, and what does it not prove?**
   A schema proves structural conformity and type correctness (e.g., this is a list of financial metrics with required fields). It does not prove that the data is true, grounded in the source document, or mathematically correct.

3. **Why is an evidence quote useful but not automatically enough?**
   An evidence quote allows verification (so humans or automated systems can verify the claim against the source document). It is not enough on its own because the model might have fabricated the quote itself (hallucination) or selected a quote that doesn't actually support the extracted value.


## Session 5 — Date: 2026-07-27

### Completed
- Completed **Course 2 (RAG Applications)** of the Coursera AI Engineering Certificate.
- Mastered full RAG pipeline implementations in both **LangChain** (`RetrievalQA`, LCEL, `stuff`) and **LlamaIndex** (`SimpleDirectoryReader`, `SentenceSplitter`, `VectorStoreIndex`, `QueryEngine`, `ChatEngine`).
- Generated distilled, PDF cheat sheets for all Course 2 labs ([lab_2_cheatsheet.pdf](file:///Users/ankitmalhotra/Developer/ai-engineering-lab/coursera_notes/lab_2_cheatsheet.pdf), [lab_course2_mod1_cheatsheet.pdf](file:///Users/ankitmalhotra/Developer/ai-engineering-lab/coursera_notes/lab_course2_mod1_cheatsheet.pdf), [lab_course2_mod3_cheatsheet.pdf](file:///Users/ankitmalhotra/Developer/ai-engineering-lab/coursera_notes/lab_course2_mod3_cheatsheet.pdf)).
- Generated annotated reference scripts for RAG and LlamaIndex ([rag_lab_explained.py](file:///Users/ankitmalhotra/Developer/ai-engineering-lab/coursera_notes/rag_lab_explained.py), [icebreaker_bot_explained.py](file:///Users/ankitmalhotra/Developer/ai-engineering-lab/coursera_notes/icebreaker_bot_explained.py)).
- Historical decision (superseded on 8 August): complete courses first, then use project sprints. The current rule pairs one course topic with one matching portfolio proof each week.

### Key Concepts Mastered
- **LangChain vs. LlamaIndex Design Philosophies:** LangChain is granular & modular; LlamaIndex is integrated & batteries-included.
- **`query_engine.query()` vs. `chat_engine.chat()`:** `.query()` is stateless (single-shot lookups); `.chat()` is stateful (multi-turn memory).
- **LlamaIndex Relationships:** Graph pointers stored directly in `TextNode.relationships`, enabling 1-database parent-child retrieval.

## Session 7 — Date: 2026-08-07

### Completed
- **Course 2 Revision Labs Completed:** Successfully completed the LangChain LCEL Challenge (`langchain_scratch_challenge.py`) and LlamaIndex Engine Challenge (`llamaindex_scratch_challenge.py`). Built a dual-framework reference (`dual_framework_rag_lab.py`).
- **Agent Collaboration Safety:** Identified root cause of AI code overwriting. Established strict rules: AI must run `view_file` before edits, and must use `replace_file_content` for surgical updates rather than overwriting entire files (documented in `rca_code_loss_fix.md`).
- **Security Audit & Hardening:** Stripped all hardcoded API keys (`AIzaSy...`, `sk-or-v1...`) from scripts. Implemented a robust `sys.exit()` guard ensuring keys are only loaded from the `.env` file.
- **Git Repository Organization:** Secured `.gitignore` against accidental key leaks and excluded large binary vector DB folders (`chroma_db`, `llama_storage`). Created an `.env.example` file for safe collaboration.
- **Master Notes Compiled:** Finalized formatting of `course_2_master_revision.md` and compiled the Executive Edition PDF.
- **Git Push:** Successfully committed and pushed 31 files representing all of the Course 1 and Course 2 materials to the remote repository.

### Next Step
- Historical next step (superseded on 8 August): start Course 6. The learner later clarified that Course 6 had not started; the current focus is Course 3 only.

## Session 8 - Date: 2026-08-08

### Completed

- Audited the entire repository, progress records, revision PDFs, project implementation, dependency surface, and original 16-week plan against current AI application engineering expectations.
- Initially recorded Course 6 as started; this was corrected later the same day. Courses 1-2 are complete, while Courses 3, 4, and 6 have not started.
- Reordered the remaining plan around the missing retrieval foundation before agent work.
- Replaced the “courses first, project later” rule with one weekly course topic plus one matching portfolio proof to reduce context switching while retaining hands-on progress.
- Corrected master notes that overstated determinism, grounding, production adoption percentages, caching latency/savings, self-consistency, and framework capabilities.
- Reframed the repository and README honestly as a learning/portfolio prototype.
- Attempted to rerun the project tests. The checkout had no `.venv/bin/pytest`, and the bundled document runtime also lacked pytest; restoring and validating the development environment is therefore the first Week 4 engineering task.

### Industry-aligned decisions

- Evaluation begins with the first retrieval baseline, not at the end of the plan.
- Retrieval and generation will be measured separately.
- FastAPI/reliability/observability precede complex agents.
- Direct Python workflows precede LangGraph; agents are added only when dynamic routing/state provides value.
- Tool authorization remains in application code, with explicit budgets and auditability.
- MCP work includes least privilege and denied-case security tests.
- Deployment evidence includes threat modeling, current NIST/OWASP guidance, OpenTelemetry-compatible traces, and EU AI Act awareness.

### Exact next step

Superseded later on 8 August: the learner clarified that Course 6 had not started and requested fully sequential work blocks.

## Session 9 - Date: 2026-08-08

### Progress correction and working preference

- Confirmed that Course 6 has not started; the learner was only about to begin it.
- Confirmed that course study and project implementation must never be scheduled simultaneously.
- Adopted the exclusive block sequence: complete one course, pause Coursera, complete its project sprint, then begin the next course.
- Set the current single goal to Course 3 only.
- Set the existing financial earnings project to resume immediately after Course 3 in a dedicated retrieval sprint.
- Added root-level project instructions so future Codex tasks read and maintain the same progress files automatically after meaningful milestones.

### Exact next step

Complete Course 3. Do not work on the project or Course 6 during this block.

## Session 10 - Date: 2026-08-08

### Course 3 started

- Started Course 3, Vector Databases for RAG, as the sole active learning block.
- Kept the financial-project retrieval sprint and all other courses paused in accordance with the sequential-work rule.
- Set the first focus to the module on vector databases and Chroma architecture.

### Exact next step

Begin the Course 3 module on vector databases and Chroma architecture.

## Curriculum reference - Date: 2026-08-08

- Reviewed the learner-provided Coursera certificate curriculum covering all ten courses.
- Recorded exact course titles, durations, and advertised learning outcomes in `coursera_notes/certificate_curriculum.md`.
- Confirmed Course 3 is a nine-hour course covering vector/traditional database differences, ChromaDB operations, similarity search, recommendation systems, and internal RAG mechanisms.
- Confirmed Course 6 is an eleven-hour course and remains not started.
- Preserved the newer shared-workspace state: Course 3 is in progress as the sole active block.

## Credential guardrails - Date: 2026-08-08

- Confirmed local `.env` files are ignored and not tracked without reading or displaying their contents.
- Added persistent API-key safety rules for every future task and generated practice lab.
- Added a value-redacting repository secret scanner covering common provider keys, GitHub/AWS credentials, private keys, sensitive filenames, and generic hardcoded secret assignments.
- Activated pre-commit and pre-push hooks and added the same scanner to GitHub Actions.
- Added `SECURITY.md` with safe environment-variable usage and an immediate revoke/rotate procedure for suspected exposure.
- Verified the current repository passes the scan and the scanner's detection self-test.

## Course 3 manual similarity lab prepared - Date: 2026-08-08

- Added `coursera_notes/course_3_similarity_search_lab.py` as an unsolved, dependency-free learner challenge.
- Added automated checks for L2 distance, dot product, normalization, cosine similarity/distance, dimensionality errors, zero vectors, top-k validation, ranking, and normalized-vector identities.
- Corrected two weaknesses in the source lab: negative dot product is not labeled a proper distance metric, and the optimized pairwise calculation does not depend on an already-computed matrix.

### Exact next step

Implement the seven TODO functions, run the lab until every check passes, and submit the code plus review-question answers for evaluation.

## Course 3 manual similarity implementation verified - Date: 2026-08-08

- Implemented L2 distance, dot product, L2 norm, normalization, cosine similarity/distance, and top-k cosine ranking using standard Python.
- Passed every automated correctness and edge-case check.
- Retrieved `software-lead` and `software-qa` in the expected order for the teaching query.
- Completed the helper-reuse and formatting cleanup; the seven conceptual review answers remain.

### Exact next step

Submit the seven review answers for evaluation.

## Course 3 manual similarity lab completed - Date: 2026-08-08

- Completed and verified the dependency-free manual similarity-search challenge.
- Explained when distance scores rank lower values and similarity scores rank higher values.
- Explained magnitude sensitivity, normalization, zero-vector failure, dimensional compatibility, model-specific metrics, and the limits of similarity as evidence.
- Recorded the answers as valid question-answer pairs in the executable lab.

### Exact next step

Continue Course 3 Module 1 with ChromaDB architecture, collections, and operations.

## Course 3 ChromaDB filtering reading - Date: 2026-08-09

- Distinguished metadata eligibility (`where`), literal document-content filtering (`where_document`), and semantic vector ranking (`query_texts` or `query_embeddings`).
- Recorded comparison, membership, and logical operators with a realistic combined query and plain-English interpretation.
- Added failure cases for case-sensitive text matching, metadata type consistency, missing keys with `$nin`, overly restrictive filters, destructive filtering, and trusted authorization scope.
- Established a persistent note-writing standard based on mental models, contrasts, examples, failure cases, memory hooks, and recall checks so course notes remain useful after a long gap.

### Exact next step

Continue Course 3 Module 1 with ChromaDB filtering practice, then collection operations.

## Course 3 ChromaDB similarity search and HNSW reading - Date: 2026-08-09

- Distinguished the embedding model's geometry, the distance metric's definition of closeness, and the vector index's role in accelerating nearest-neighbor search.
- Recorded HNSW's layered-graph mental model and separated the query-time cost of `ef_search` from construction/indexing costs and graph-memory effects.
- Clarified that Chroma returns distances rather than calibrated relevance probabilities and that query results are nested per input query.
- Corrected the course's deployment-general claim: current single-node Chroma uses HNSW, while distributed Chroma and Chroma Cloud use SPANN.
- Used the `polar bear` versus `polars` example to separate embedding/data failures from ANN index misses and documented how exact-search comparison isolates ANN recall.

### Exact next step

Practice ChromaDB similarity search and result interpretation, then continue collection operations.

## Course 3 local ChromaDB similarity lab prepared - Date: 2026-08-10

- Recreated the learner-provided online grocery similarity-search lab as an unsolved local exercise with the same SentenceTransformer model and cosine-distance objective.
- Split the work into nine sequential TODOs covering stable IDs, aligned metadata, embedding configuration, collection creation, ingestion, query batching, similarity search, nested-result parsing, and display.
- Added a dependency-free fast checker using fake Chroma objects and an optional integration checker that loads the real model and verifies 14 documents plus three batched top-3 queries.
- Added an isolated dependency file, setup guide, review questions, and a Git ignore rule for `.venv-course3`.
- Verified both Python files compile, the checker passes against a temporary in-memory reference implementation, and the unsolved lab correctly stops at TODO 1.

### Exact next step

Implement `build_ids` in the local lab, run the fast checker, and submit the result for review.

## Course 3 ChromaDB mental-model guide - Date: 2026-08-09

- Consolidated the ChromaDB architecture video, filtering reading, and similarity-search/HNSW reading into one editable long-term revision guide.
- Added original vector diagrams for the ingestion pipeline, collection anatomy, filtering funnel, embedding space, HNSW layers, index lifecycle, failure diagnosis, and RAG boundary.
- Used layman analogies, worked code, course-claim corrections, a one-page revision sheet, and ten self-check questions with answers.
- Generated a 15-page A4 PDF, rendered every page, removed overflow pages, and corrected final diagram and table legibility issues.
- Preserved the current checkpoint: this revision artifact does not by itself complete the practical ChromaDB similarity-search objective.

### Exact next step

Practice ChromaDB similarity search and result interpretation, then continue collection operations.

## Course 3 local ChromaDB similarity lab fast implementation completed - Date: 2026-08-16

- Implemented all nine local-lab TODOs: stable IDs, aligned metadata, embedding configuration, cosine collection creation, ingestion, query normalization, batched querying, nested result extraction, and ranked display.
- Confirmed all nine TODOs pass together in the official dependency-free fast checker.
- Kept the lab partially complete because the real Chroma integration run and all eight review-question answers remain pending.
- The learner chose to continue the Course 3 study block; no project work or another course starts in parallel.

### Exact next step

Continue Course 3 with ChromaDB collection and database operations, then return to the pending integration run and review questions before marking the similarity-search lab complete.

## Course 3 Module 2 database operations video reviewed - Date: 2026-08-16

- Added the collection-versus-record operation model to the durable notes: create/get/modify collections and add/get/update/delete records.
- Recorded that `get` retrieves records without similarity ranking and omits embeddings unless explicitly included, while `update` must keep document text and embedding geometry aligned.
- Preserved the safety and version boundaries: inspect delete matches before removal, enforce authorization scope, and rebuild/re-embed when changing the embedding model, dimensionality, or distance metric.

### Exact next step

Continue Course 3 Module 2 with the next lesson or practice activity on ChromaDB operations.

## Course 3 employee-search lab prepared - Date: 2026-08-16

- Audited the downloaded employee-search lab against the completed grocery similarity lab.
- Identified existing coverage: embedding setup, collection creation, aligned ingestion, semantic querying, optional filtering, nested results, and ranked display.
- Created an eight-TODO local lab for the remaining useful skills: structured-row document design, filterable metadata, exact `get` queries, `$and`/`$gte`/`$in` filters, filtered semantic ranking, updates, and previewed deletion.
- Corrected the source lab's embedding-function placement, `add` versus `upsert` wording, fixed-score assumptions, unused argument, broad exception handling, and overclaims about filtered candidates and full-text search.
- Verified both Python files compile, the unsolved lab stops at TODO 1, the checker passes against a temporary reference implementation, and the repository secret scan passes.

### Exact next step

Implement `build_employee_document` in the local employee-search lab, run the fast checker, and submit TODO 1 for review.

## Course 3 “How Vector Databases Power RAG” video reviewed - Date: 2026-08-16

- Recorded the offline and online RAG flow: chunk and embed source content, store vectors/text/metadata, embed the query with the same model, filter and retrieve candidates, then assemble the augmented prompt outside the database.
- Clarified that vector databases commonly handle embedding (when configured), storage, filtering, nearest-neighbor retrieval, and returning candidate content; chunking, reranking, authorization/business rules, prompt construction, and LLM integration remain application/framework responsibilities.
- Preserved the key failure boundaries: mismatched models, poor chunks, stale embeddings after material changes, and the fact that retrieval does not guarantee a correct answer.
- Paused the employee-search lab at TODO 1 so the learner can continue the Course 3 sequence.

### Exact next step

Continue Course 3 Module 2 with the next course item; return to the employee-search lab later.

## Course 3 constrained food recommendation/RAG lab prepared - Date: 2026-08-16

- Audited the 3,486-line downloaded food search/RAG project against the two existing local Course 3 labs.
- Removed repeated collection setup, CRUD, display-only CLI loops, unused conversation history, provider-specific boilerplate, and misleading confidence-percentage presentation.
- Created a nine-TODO final lab covering dynamic dietary filters, filter-then-rank retrieval, typed result parsing, source-labeled RAG context, an evidence-bounded prompt, citation membership checks, and deterministic fallback.
- Kept the generator provider-independent and credential-free; the optional integration check requires only ChromaDB and the existing local SentenceTransformer model.
- Verified both Python files compile, the unsolved checker stops at TODO 1, all nine checks pass against an in-memory reference implementation, and the repository secret scan passes.

### Exact next step

Complete the employee-search lab from TODO 1, then complete the food recommendation/RAG lab from TODO 1; run their fast and real integration checks and answer their review questions before the Course 3 completion review.


## Curriculum refresh - Date: 2026-09-12

- Reviewed the saved ten-course certificate, authoritative checkpoint, progress tracker, study rules, and original plan against dated primary engineering guidance through 12 September.
- Kept the strict course-then-project sequence and Course 3 as the only current learning block. No completion was inferred from elapsed time.
- Updated plan v2.2 with bounded context management, held-out/calibrated evaluation, resettable tool scenarios, model/configuration regression checks, financial PDF parsing checks, and current MCP protocol/SDK compatibility.
- Kept multi-agent context modes as optional awareness; no new mandatory course/framework. Preserved the original certificate curriculum snapshot.
- Replaced expired calendar targets with completion-based blocks and aligned retrieval implementation with Sprint A in the milestone tracker.
- Regenerated the six-page plan PDF and visually checked every page. Fixed the generator to use the source version in its footer; verified all six revision footers and passed the repository secret scan. Confirmed `.githooks` and the CI secret-scan step remain configured.

### Exact next step

Complete the employee-search lab from TODO 1, then the food recommendation/RAG lab, and close pending integration checks and review answers before Course 3 completion.


## Approved course route implemented - Date: 2026-09-12

- Saved the learner-approved Course 3/4/6/7/9 route, selective study depth, deferred Course 5/8 priorities, and conditional Course 10 project reuse in plan v2.3.
- Distinguished portfolio optionality from full certificate requirements; deferred certificate courses use separate blocks after the initial route.
- Added specific sprint references and requirements/hints/review coaching with decreasing guidance, targeting independent application and repetitive-course frustration.
- Updated the progress tracker, session checkpoint, and lab guidelines while preserving existing changes and all completion states.
- Regenerated the seven-page plan PDF and visually verified every page. Confirmed all revision footers, unchanged completed tracker entries, `.githooks`, and the CI secret-scan step; the repository secret scan passed.

### Exact next step

Resume Course 3 employee-search lab at TODO 1. The learner implements the core logic; assistance supplies hints and review. Project implementation stays paused until Course 3 completion.


## Project-driven learning adopted - Date: 2026-09-12

- Learner explicitly replaced the course-first workflow: videos are boring; project tasks, prepared notes, and targeted references now drive learning. One task at a time remains the rule.
- Full IBM certificate remains a goal. Course 3 video study is paused/incomplete; assessments are reconciled separately at project milestones. Existing labs remain pending gap practice, not project prerequisites.
- Added a substantial interview-ready note standard: concepts, mechanics, examples, trade-offs, failures, interview answers/follow-ups, honest project evidence, and recall checks.
- Updated AGENTS.md, plan v3.0, guidelines, progress, and authoritative checkpoint. No learner implementation or course completion claimed.
- Inspected the existing splitter and tests: overlap is unused and long paragraphs can exceed the limit. These establish the next learning task.
- Regenerated and visually verified the five-page plan PDF. Verified completed checkboxes are unchanged, the secret scan passes, and Git hooks/CI retain secret scanning.

### Exact next action for another chat

Read the checkpoint/guidelines; create and teach `docs/learning_notes/01_chunking_and_source_metadata.md`; then give a small chunking exercise for the learner to implement in the existing project. Include interview preparation and hints, not the full solution. Verify the test environment as needed.


## Sprint A chunking lesson and first exercise prepared - Date: 2026-09-12

- Created `docs/learning_notes/01_chunking_and_source_metadata.md` as a self-contained lesson covering character/token limits, recursive boundary fallback, oversized paragraphs, overlap semantics, stable IDs, source/page/section metadata, financial tables, trade-offs, failures, evaluation, interview answers, follow-ups, misconceptions, and recall questions.
- Kept the project evidence honest: the current splitter still groups only blank-line paragraphs, ignores overlap, and can emit oversized chunks; typed provenance, stable IDs, table-aware ingestion, embeddings, persistence, and retrieval remain planned.
- Repaired the ignored `.venv` with the pinned requirements and verified the pre-exercise baseline: all 18 application tests passed and the repository secret scan passed. The environment is not yet a clean-install proof because a pre-existing extra `langgraph-sdk` package conflicts with the pinned `websockets` version.
- Ruff passes for the maintained `src` and `tests` scope. A full `src tests scripts` check remains blocked by two pre-existing issues in the untracked `scripts/generate_chromadb_mental_model_pdf.py`: an unused import and a semicolon-separated statement.
- Added two intentionally failing learner-exercise checks for splitting an oversized paragraph without losing words and hard-splitting one indivisible word. No production solution, overlap implementation, or metadata implementation was supplied.

### Exact next action

The learner implements only the oversized-paragraph fallback in `split_document` with `chunk_overlap=0`, runs the focused tests, and submits the change for review. Overlap is the next changed requirement after this exercise passes and is explained.


## Quant-finance curriculum integration - Date: 2026-09-12

- Accessed the learner's Reddit guide and checked the role/interview, learning-resource, financial-data, and research-validation claims against primary sources. Kept role-specific preparation and active practice; omitted unsupported platform rankings, universal score/degree rules, and preparation promises.
- Updated plan v4.0 around one financial-evidence and quantitative-research system. Added a sequential Sprint Q after retrieval/evaluation, with probability/statistics, point-in-time data, baselines, chronological experiments, costs, bias checks, and a reproducible research memo.
- Created `docs/quant_finance_curriculum_design.md` with role options, targeted mathematics, a later diagnostic, data/experiment contracts, failure demonstrations, and interview answer outlines/follow-ups. AI + quant research engineering is provisional; no specialization was selected on the learner's behalf.
- Integrated financial provenance and research-run controls into the existing AI/service/tool/recovery/deployment sprints. Added the quant motivation to the existing chunking lesson and corrected the README's stale course-first status.
- Preserved learner ownership and the exact next exercise. No core implementation, quantitative mastery, trading performance, or certificate completion is claimed. The learner's 1-2 hours/day informs a provisional 220-360-hour core estimate; outstanding certificate work and specialist extensions require separate time.
- Regenerated the nine-page plan PDF and visually inspected every page; verified all v4.0 revision footers. Markdown/Python whitespace checks, scoped PDF-generator Ruff, and the secret scan passed; `.githooks` and CI still run secret scanning. Verified the splitter and exercise-test hashes are unchanged; did not rerun the intentionally failing application exercise suite for this documentation-only change. Generic Git whitespace checking also reports PDF-format whitespace, so text-source checks excluded binary artifacts.

### Exact next action

Continue the existing oversized-paragraph fallback exercise in `split_document` with `chunk_overlap=0`. Let the learner implement it, then provide hints/review and test the changed requirement. Do not start backtesting or a second mathematics course today.

## Quant research direction confirmed - Date: 2026-09-12

- Learner explicitly selected quant research as the overall direction. Replaced the provisional research-engineering route in plan v4.1, the curriculum companion, current checkpoint, progress, guidelines, and README.
- Promoted deeper mathematics/statistics, financial models, market-data research, paper replication, and an independent extension into required Sprint R after Q. AI/service capabilities support research; researcher/developer/trader selection is no longer pending.
- Clarified that the earlier 220-360-hour estimate covers the narrower initial project, not the expanded research curriculum. A new total requires the mathematics diagnostic and observed learning pace.
- Preserved the learner-owned oversized-paragraph exercise as the next action. No implementation, mastery, or course completion was added.
- Regenerated the nine-page v4.1 plan PDF and visually checked every page and revision footer. The repository secret scan and Markdown/Python whitespace checks passed.

## Plan v4.2 sequence revision - Date: 2026-10-06

- Project moved from Codex to Claude. Codex produced a read-only handoff audit: 18 application tests passing and 2 intentional exercise failures; no unpushed commits; the newest planning and exercise files are uncommitted.
- Claude reviewed plan v4.1 and the learner approved an update. v4.2 keeps the quant-research direction, research standards, coaching rules, and full-certificate goal.
- Changes: Sprint A split into A-core and A-provenance; six-question mathematics diagnostic moved into A-core; Q1 and a first Kenneth French factor replication (Q-R1) moved ahead of Sprint B; SEC XBRL facts are the primary first-experiment feature source; Sprint B follows Q3; C-F sized to certificate and research need; engineering and quant tracks alternate by day or week; planning capped at about 10% of study time; every study session logged with minutes and track.
- Reason: no study session was logged after 12 September and no learner implementation since 16 August, and in v4.1 all quant work sat behind Sprints A and B.
- Updated the plan, curriculum companion (v1.2), checkpoint, progress, README, and lab guidelines. Regenerated only the 11-page plan PDF and checked every page and footer.
- No learner exercise was implemented and no course completion changed.

### Exact next action

Learner implements the oversized-paragraph fallback in `split_document` with `chunk_overlap=0`. On the next quant-track day: the six-question diagnostic, without AI answers.
