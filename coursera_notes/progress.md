# Coursera and Portfolio Progress

Last reviewed: 12 September 2026 (quant-finance curriculum integrated; learning status unchanged)

Subscription started: 17 July 2026 (€42/month)

Authoritative ten-course curriculum: `coursera_notes/certificate_curriculum.md`, captured from the learner-provided Coursera PDF on 8 August 2026.

## Current source of truth

- Current focus: Sprint A, chunking/source metadata. The interview-ready lesson and first oversized-paragraph exercise checks are prepared; learner implementation is pending.
- Course 1: complete.
- Course 2: complete, including revision labs.
- Course 6: not started. The learner was about to begin it but corrected the earlier record.
- Course 3: incomplete; video-led study paused. Requirements will be reconciled at the Sprint A checkpoint.
- Course 4: not started.
- Main project: typed structured extraction and introductory prompt/chunking utilities exist; production retrieval, API, evaluation, observability, agents, MCP, and deployment do not yet exist.
- Quant direction: quant research is the learner's confirmed overall goal in plan v4.1, kept in v4.2 (6 October 2026), which moves the diagnostic, Q1, and a first factor-data replication ahead of Sprint B. Mathematical/statistical depth, financial modeling, replication, and independent research are core requirements; AI/engineering support them. Quantitative lessons and experiments remain planned, not completed.

## Course tracker

### Course 1 - Develop Generative AI Applications: Get Started (10 hours)

- [x] Generative AI foundations
- [x] Prompt engineering, in-context learning, and templates
- [x] LangChain introduction
- [x] Master revision guide corrected and regenerated

### Course 2 - Build RAG Applications: Get Started (7 hours)

- [x] RAG components and summarization lab
- [x] LangChain retrieval application and Gradio lab
- [x] LlamaIndex/Granite bot lab
- [x] LangChain and LlamaIndex revision challenges
- [x] Master revision guide corrected and regenerated

### Course 3 - Vector Databases for RAG: An Introduction (9 hours, in progress)

- [ ] Vector databases versus traditional databases
- [ ] ChromaDB collections, update, delete, and management operations
  - [x] Review the essential database-operations video and create a gap-focused local lab
  - [ ] Complete eight employee-search and safe-CRUD TODOs, then pass fast and integration checks
- [x] Manual similarity search: L2, dot product, cosine, normalization, and top-k ranking
- [ ] ChromaDB similarity search
  - [x] Implement all nine local-lab TODOs and pass the dependency-free fast checker
  - [ ] Run the real Chroma integration checker and answer all eight review questions
- [ ] Vector-similarity recommendation system
  - [ ] Complete the nine-TODO constrained food recommendation/RAG lab, then pass fast and integration checks
- [ ] Key internal RAG mechanisms
- [ ] Apply relevant concepts in Project Sprint A under `src/`; course completion is tracked separately

### Course 4 - Advanced RAG with Vector Databases and Retrievers (8 hours)

Priority: learn through Sprint B; reconcile course requirements after Sprint B. Focus on retrieval strategies and failure diagnosis. Minimise repeated setup and UI work.

- [ ] Advanced retrieval patterns
- [ ] FAISS, ChromaDB, and HNSW concepts
- [ ] Advanced retrievers with LlamaIndex and LangChain
- [ ] LangChain/FAISS/Gradio RAG application
- [ ] Add hybrid retrieval/reranking and measure retrieval quality

### Course 5 - Build Multimodal Generative AI Applications (8 hours, deferred)

- [ ] Revisit for scanned-page, table, or chart understanding when needed, or for certificate completion
- General image/video generation is lower priority for this project.

### Course 6 - Fundamentals of Building AI Agents (11 hours, not started)

Priority: complete after retrieval and service foundations; focus on validation, execution loops, failures, and whether an agent is needed.

- [ ] Function calling, chaining, and tool orchestration
- [ ] Manual tool-call handling and parsing
- [ ] Built-in agent labs
- [ ] Study tools after retrieval quality and service foundations; reconcile Course 6 after Sprint D

### Course 7 - Agentic AI with LangChain and LangGraph (11 hours)

Priority: complete with depth in state, branching, checkpoints, recovery, and human approval. Elaborate multi-agent examples are introductory exposure.

- [ ] Stateful workflows
- [ ] ReAct architecture
- [ ] Agentic RAG and multi-agent design

### Course 8 - Agentic AI with LangGraph, CrewAI, AutoGen and BeeAI (13 hours, deferred)

Priority: skip for initial job readiness; revisit for certificate completion or a specific role.

- [ ] Compare patterns and frameworks
- [ ] Do not build duplicate demos unless a target job explicitly asks for a framework

### Course 9 - Build AI Agents using MCP (10 hours)

Priority: complete after safe tool calling; verify course protocol/SDK examples against current documentation.

- [ ] MCP architecture, tools, resources, and prompts
- [ ] FastMCP server
- [ ] STDIO and Streamable HTTP clients
- [ ] Sampling, roots, permissions, and user approval
- [ ] Build a least-privilege, read-only MCP capability with security tests

### Course 10 - RAG and Agentic AI Capstone Project (14 hours)

- [ ] Complete last if pursuing the certificate; reuse the financial project only where assessment rules permit
- [ ] If required, complete the prescribed submission separately without creating a second polished portfolio project

## Project-driven sequence

`Sprint A: retrieval/provenance -> Sprint B: retrieval quality/as-of/evals -> Sprint Q: quantitative foundations/research -> Sprint R: research depth/replication/independent extension -> Sprint C: service -> Sprint D: safe tools -> Sprint E: state/recovery -> Sprint F: MCP/security/deployment -> research portfolio/interviews`

Related teaching notes, references and learner implementation belong in the same task. This supersedes the earlier exclusive course/sprint alternation. Reconcile Courses 3, 4, 6, 7, and 9 after their matching milestones. The learner wants the full certificate; later complete required Course 5/8 work and Course 10, not just the initial portfolio route.

## Independent evidence and certificate checks

- Practical mastery requires relevant tests, a changed requirement, and an independently explained failure; it does not complete a Coursera course automatically.
- Check actual platform requirements before skipping any item. Track assessed completion separately from optional local practice and project evidence.
- Preserve all outstanding local lab/integration/review work; use it selectively for gaps instead of requiring it before the project.
- Each new feature gets interview-ready notes and model answers under `docs/learning_notes/`. Plan v4.2, its quant-finance companion, and the lab guidelines define the standard. New quantitative notes must include assumptions, worked numerical examples, failure cases, and baseline comparisons.

## Portfolio milestones

### Milestone A - Sprint A: retrieval foundation (current focus; build pending)

- [x] Create the interview-ready chunking/source-metadata lesson
- [ ] Complete and review the first oversized-paragraph chunking exercise
- [ ] Clean install runs tests and lint
- [ ] Chunking handles long paragraphs and overlap correctly
- [ ] Real ingestion, embeddings, persistent vector index, and retrieval under `src/`
- [ ] Financial PDF tables, units, and source pages checked against originals
- [ ] Versioned provenance distinguishes reporting period, filing/publication evidence, and ingestion time
- [ ] Versioned extraction/retrieval test cases exist
- [ ] README describes the repository as a learning prototype

### Milestone B - Sprint B: retrieval quality and evaluation

- [ ] Retrieval foundation from Sprint A verified before quality tuning
- [ ] Stable document/chunk metadata and citations
- [ ] Dense plus sparse retrieval and optional reranking
- [ ] Context budgets and feasible full-document baseline evaluated
- [ ] Held-out cases and any model judge calibrated against human review
- [ ] Retrieval and answer metrics reported separately
- [ ] Injection, conflict, missing-fact, and refusal cases included
- [ ] As-of retrieval excludes future/amended/unknown-availability evidence under an explicit policy
- [ ] Numeric fact correctness checked separately from quote presence and schema validity

### Milestone Q - quantitative foundations and research (planned, not started)

- [ ] Assess mathematics gaps and choose targeted revision, not a second parallel course
- [ ] Explain returns, compounding, probability, covariance, regression, and sampling uncertainty
- [ ] Learner implements deterministic return/risk calculations with hand-checked fixtures
- [ ] Verify a legally usable market-data source and record historical-universe/data limitations
- [ ] Build a source-backed point-in-time dataset with documented availability/execution policies
- [ ] Predeclare one hypothesis, baseline, target, metrics, splits, and rejection criteria
- [ ] Compare simple non-LLM baselines using chronological validation and a frozen final holdout
- [ ] Test leakage/overlapping labels and report costs, selection bias, trial history, and LLM temporal limitations
- [ ] Reproduce a research memo; a well-supported negative result is acceptable
- [ ] Explain a changed requirement independently, then progress into required research depth

### Milestone R - quant-research depth (required, not started)

- [ ] Derive and implement core mathematical/statistical model operations with assumptions and failure examples
- [ ] Study time-series/panel models, statistical learning, optimization, and stochastic-process foundations through research tasks
- [ ] Investigate market-price/factor data beyond document question-answering
- [ ] Evaluate factor/risk exposure, covariance estimation, constrained portfolios, turnover, and costs
- [ ] Reproduce a scoped empirical paper result with documented data/method deviations
- [ ] Design an independent hypothesis/extension, maintain the trial history, and defend its frozen evaluation
- [ ] Present a research defence covering economic meaning, uncertainty, robustness, negative findings, and changed assumptions

### Milestone C - service and operations sprint

- [ ] FastAPI endpoints and provider adapters
- [ ] Background ingestion, Postgres/pgvector, bounded retries/timeouts
- [ ] Unit, integration, and contract tests without live API calls
- [ ] Structured logs and OpenTelemetry-compatible traces
- [ ] Model/prompt/retrieval versions recorded and changes regression-evaluated

### Milestone D - tools, LangGraph, and MCP project sprints

- [ ] Direct Python tool workflow with Pydantic schemas and authorization
- [ ] LangGraph only where state/recovery is useful
- [ ] Iteration, token, time, and tool budgets
- [ ] Resettable tool scenarios and repeated agent outcome/behavior checks
- [ ] Context summary/resume preserves evidence and authorization boundaries
- [ ] MCP protocol/SDK compatibility verified against current stable docs
- [ ] Read-only MCP capability and security boundary tests

### Milestone E - deployment and job package

- [ ] Docker/cloud deployment, health checks, limits, and rollback notes
- [ ] Threat model and red-team regression cases
- [ ] Evaluation table, architecture diagram, runbook, and demo video
- [ ] Two project deep dives and two system-design mocks
- [ ] Targeted applications underway

## Immediate next action

Implement the first learner-owned change in `split_document`: split oversized paragraphs on word boundaries where possible and hard-split an indivisible word, using `chunk_overlap=0`. Pass the two focused tests and submit the change for review; overlap and metadata remain later changed requirements.

## Strategy change - 12 September 2026

The learner replaced v2.3's course-first restriction with project-driven study plus substantial interview-ready notes. Full certificate completion remains an explicit goal. Course 3 video study is paused, not complete. No completed checkbox or project implementation changed in this update.

## Quant-finance integration - 12 September 2026

The learner requested deep integration of quant finance into the existing course design. Plan v4.0 now carries the financial research use case through all AI sprints and adds Sprint Q after B. The detailed companion is `docs/quant_finance_curriculum_design.md`. No quant mastery, market-data access, trading performance, or new course completion is inferred from this design. Core effort is provisionally 220-360 focused hours at the stated 1-2 hours/day; review the estimate after ten sessions. Certificate submissions and any chosen specialist extension remain separate work.

## Quant research confirmed - 12 September 2026

The learner selected quant research as the overall direction. Plan v4.1 supersedes the provisional research-engineering route and makes Sprint R mandatory. AI/service capabilities support the research objective. The earlier hour range applies only to the narrower initial project; estimate the broader curriculum after assessing mathematics and observed learning pace. Completed course/exercise states are unchanged.
