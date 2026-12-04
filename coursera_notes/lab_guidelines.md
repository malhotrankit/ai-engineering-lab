# Course and Lab Execution Guidelines

Last revised: 12 September 2026

## Purpose

Use the financial-document project, interview-ready notes, and targeted primary sources to acquire and apply concepts. Use Coursera to complete the certificate requirements. Course completion is not a substitute for implementation, evaluation, or a defensible architecture decision.

## Source-of-truth rule

At the end of a meaningful study or build session, update only the records affected by the work:

- `coursera_notes/progress.md` for course and milestone status.
- `learning_log.md` for concepts learned, decisions, failures, and evidence.
- `docs/session_context.md` for the current checkpoint and exact next action.
- A master note or interview file only when new material is genuinely useful.

Do not edit five files on every conversational turn. Do not regenerate a PDF unless its Markdown source changed. PDF generation is handled by `scripts/generate_learning_pdfs.py`.

## Long-term recall note standard

Write course notes so they remain understandable after a long gap, without requiring the original video or reading. Do not copy a transcript into the notes. For each durable concept:

1. Start with the problem it solves and one plain-language mental model.
2. Place it in the larger system or data flow so its role is visible.
3. Contrast terms that are easy to confuse.
4. Include one small, realistic example and translate it into ordinary English.
5. Record important failure cases, safety boundaries, and version-sensitive syntax.
6. End with a short memory hook or recall check.

Prefer descriptive headings, complete explanations, and examples with meaningful names over isolated definitions or unexplained API fragments. Keep the notes concise enough to revise, but never so compressed that they look alien months later.

## Struggle, skim, skip

### Struggle - implement and explain

Use for skills that employers test and the project needs: Python typing/async, Pydantic boundaries, retrieval, chunking, metadata, hybrid search, reranking, evaluation, FastAPI, retries/timeouts, safe tool calls, LangGraph state, MCP security, observability, and Docker deployment.

The learner should write the key logic, predict failure cases, and explain trade-offs. Assistance should guide and review rather than dump a complete lab solution unless explicitly requested.

### Skim - understand the trade-off

Use for alternate frameworks, UI-only demos, legacy APIs, or features that broaden awareness but do not improve the portfolio. Record the abstraction and one use case; do not reproduce boilerplate.

### Skip - low job value now

Skip repetitive prompt variations, deprecated memory/chain syntax, duplicate multi-agent demos, and provider-specific UI work that does not support a target job.

## Coaching for independent implementation

The learner identified independent application and slow/repetitive lessons as the main obstacles. Start with a project task and teaching notes; use existing TODO labs only when they address a gap.

- Define inputs, expected outputs, and two failure cases; let the learner attempt the core logic with documentation.
- Provide requirements and review first. If blocked, escalate from a question to a conceptual hint to pseudocode. Gradually reduce guidance; do not supply full solutions unless explicitly requested.
- Treat a changed requirement, passing checks, and an independently explained failure as the practical exit evidence. Do not mark mastery from AI-written code alone.
- Skim concepts already applied independently, but complete required assessments and pending integration/review checks.
- During project sprints use only references needed for the current feature: Chroma/Sentence Transformers for retrieval, SEC documentation for provenance, targeted evaluation guidance for A/B, and selected mathematics/statistics/financial-modeling material for Q/R. Exact links and reading targets are in plan v4.2 and `docs/quant_finance_curriculum_design.md`. Do not assign whole additional courses by default.

## Project-driven learning workflow

Approved 12 September 2026: this supersedes the earlier course-then-project rule. The financial-document project drives learning; the full Coursera certificate remains a separate completion goal.

Use one task at a time: read interview-ready notes -> attempt the feature -> use targeted documentation or hints -> test -> explain the trade-offs -> implement one changed requirement. Related reading and implementation belong in the same task. Videos are optional explanations where platform requirements permit; they are not the default learning method.

The learner writes core logic. Give requirements and review, escalating from a question to a conceptual hint to pseudocode only when needed. Supply full solutions only when explicitly requested. Use existing course labs selectively to close gaps; their completion does not block project progress.

After a project milestone, reconcile the matching course requirements and use a focused certificate session for outstanding assessments/submissions. Do not run two unrelated tasks simultaneously or mark a course complete from project mastery alone. Verify platform requirements before deciding an item can be skipped. Track project evidence and certificate completion separately.

## Interview-ready teaching notes

Before each new project concept, create a substantial, self-contained Markdown lesson in `docs/learning_notes/`; begin with `01_chunking_and_source_metadata.md`. Notes must remain understandable months later without the original video. Reuse existing explanations where sound, but fill the gaps needed for the current feature and interviews.

Every lesson includes:

1. The problem, plain-language mental model, and place in the system.
2. Mechanics, a worked example, and a diagram when it improves understanding.
3. Inputs, outputs, design decisions, and edge cases without the exercise's full solution.
4. Alternatives, trade-offs, when to use the technique, and when it is unnecessary.
5. Failure symptoms, diagnosis, testing, and relevant evaluation metrics.
6. Interview questions with concise example answers, deeper follow-ups, and misconceptions.
7. The project's application, separating planned work from implemented and measured evidence.
8. A revision summary and closed-note recall questions.
9. A small set of primary-source links with targeted sections; check version-sensitive claims.

For chunking, cover token versus character limits, overlap, paragraph boundaries, oversized paragraphs, financial tables, source/page metadata, retrieval effects, and how to justify choices. Do not present a proposed design as the learner's experience. Add durable interview questions to the interview bank when taught and reviewed; regenerate that bank's PDF when its source changes.

## Architecture rules

- Treat the repository as a learning prototype until real retrieval, evaluation, service reliability, observability, security controls, and deployment evidence exist.
- Prefer direct Python for known workflows; add LangGraph when state, branching, recovery, or approvals provide clear value.
- Pydantic validates structure, not factual support or authorization.
- Retrieved documents are candidate evidence, not proof of a correct answer.
- The application, not the model, authorizes and executes tools.
- Use FastAPI for the Python service boundary; a Java/Spring service may consume it later, but is not required for the first portfolio release.
- Introduce Postgres/pgvector as the durable store. Add Redis only for a demonstrated job-state, rate-limit, or cache requirement.
- Prefer one well-evaluated system over multiple shallow framework demos.

## Current order

Retrieval foundation (start with chunking) -> retrieval quality/as-of/evals -> quantitative foundations and research (Sprint Q) -> required research depth, replication and independent extension (Sprint R) -> supporting service/reliability -> safe tools -> state/recovery -> MCP/security/deployment -> research portfolio/interviews. Quant research is the confirmed goal; research evidence takes priority over service/framework polish. Map certificate Courses 3, 4, 6, 7, and 9 to matching milestones and close their requirements in focused certificate sessions. Courses 5 and 8 remain required for the certificate. Complete Course 10 last; reuse the project only where its assessment permits.

## Quantitative learning and evidence rules

- Quant research is the overall learning direction. Teach required mathematics, statistics, financial modeling, and independent research through sequential project tasks; AI and engineering support that work. Diagnose mathematical gaps before assigning targeted lessons.
- Quant lessons define symbols/units, work through a numerical example, state assumptions, compare a simple baseline, and show a misleading result and its diagnosis. Include interview answers/follow-ups and a small learner-owned exercise; no full solution unless requested.
- Separate source-supported facts, model interpretations, statistical associations, and economic performance. A citation, schema, high similarity score, or attractive backtest is not proof of the next category.
- Preserve point-in-time provenance, source versions, dataset/trial history, and chronological boundaries. Historical LLM knowledge can contaminate results even when retrieved documents are time-filtered; disclose model temporal uncertainty and avoid unsupported predictive claims.
- Use public/permitted source data and appropriately licensed market data, with synthetic fixtures when access is unresolved. Do not connect brokerage accounts, execute trades, or make a real-money experiment part of a learning task.
- A reproducible negative result can meet the learning gate. Do not optimize for an impressive return or mark quant-career readiness from one project. The learner has selected research; later choices concern an asset class or research method within it.
