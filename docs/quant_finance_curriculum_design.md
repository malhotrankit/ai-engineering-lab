# Quant Finance Integration: Curriculum Design and Learning Contracts

Version 1.2 - sequence aligned with plan v4.2, 6 October 2026

This companion explains the quant-finance decisions in plan v4.2. It is a design for future study, not a record of completed mathematics or implemented research features. `docs/session_context.md` remains authoritative for progress. The next exercise is still oversized-paragraph chunking; the mathematics diagnostic below is the next quant-track task, on alternating days.

## Direction and boundaries

The learner has selected quant research as the overall goal. The curriculum develops mathematical reasoning, statistical modeling, financial understanding, and independent research, with AI and engineering as supporting tools. Financial-document extraction is the entry project; market data, factor/risk analysis, portfolio modeling, and research replication are required later. The earlier provisional research-engineering direction is superseded.

This project can support evidence of research tooling, data quality, evaluation, and engineering judgment. It cannot by itself establish advanced mathematical research ability, low-latency C++ expertise, discretionary trading judgment, or a profitable investment strategy. Those claims require different evidence. No professional quant role is promised on a course-completion date.

### How the supplied post influenced the design

The [Reddit guide](https://www.reddit.com/r/quantfinance/comments/1qta7oz/the_ultimate_guide_to_breaking_into_quant_finance/) is a community resource list, not a validated syllabus. Its role distinctions and emphasis on active practice informed the design. We have not treated its commercial recommendations, firm rankings, degree generalizations, or score/timeline claims as curriculum requirements. Free primary resources and the existing project are enough to begin.

[Jane Street's interview overview](https://www.janestreet.com/join-jane-street/interviewing/) demonstrates that interview content varies by role. Its [trading guide](https://www.janestreet.com/trading-interviews/) discusses quantitative problem solving and says prior finance knowledge is not required for that process. This is an employer-specific example, not a reason to omit finance from an applied research curriculum.

## Required research progression

| Research block | Required depth | Suitable independent evidence |
|---|---|---|
| Q: first experiment | Probability, returns, inference, regression, point-in-time data, chronological evaluation | Reproduce a baseline experiment and explain its biases and uncertainty |
| R: mathematical/statistical depth | Linear algebra, calculus/optimization, time series/panel data, statistical learning, stochastic-process foundations | Derive model assumptions, implement core operations, and diagnose a failed assumption |
| R: financial models | Risk premia, factor exposures, covariance, portfolio construction, constraints, costs, relevant microstructure | Evaluate a market-data model and a constrained portfolio simulation with realistic limitations |
| R: independent research | Paper replication, economic hypotheses, robust comparisons, multiple testing, research communication | A scoped replication and independent extension with trial history and a frozen holdout |

The core (plan v4.2) is A-core -> Q1 -> Q-R1 -> A-provenance -> Q2 -> Q3 -> B -> R -> C -> D -> E -> F. Sprint R is required research depth, taught through sequential project tasks. Supporting service/agent work follows research evidence and is sized to an actual need; certificate assessments remain separately required. Later choices concern depth within quant research, such as a particular asset class or modeling style. Advanced stochastic calculus or derivatives pricing is added when that research focus needs it. Do not reopen the researcher/developer/trader choice.

The earlier 220-360-hour estimate described the initial engineering project with introductory research. It must not be presented as the duration of this broader quant-research curriculum. Establish a revised estimate from the learner's mathematical baseline and observed progress; the stated daily budget remains 1-2 hours.

## Mathematics taught through project work

Do not assign a whole mathematics course alongside implementation. At each gate, teach the missing concept with a numerical example, let the learner implement a small relevant operation, and test a changed assumption.

| Order and project connection | Concepts to understand | Evidence before moving on |
|---|---|---|
| A: retrieval vectors | Dot product, Euclidean norm, cosine, dimensions, normalized versus unnormalized scores | Explain the existing manual-similarity lab and predict a ranking change; redo only the forgotten part |
| A/B: financial facts | Ratios, units, scales, fiscal periods, percentage changes, percentage points | Detect a million-versus-billion or period mismatch even when the source quote is present |
| Q1: returns and uncertainty | Compounding, random variables, distributions, conditional probability, Bayes, expectation, variance | Hand-check a return path and a base-rate example, then test the implementation without a model call |
| Q1/Q2: modeling | Covariance/correlation, matrix notation, linear regression, residuals, loss, gradients, regularization | Explain the baseline and target; fit transformations on training data only; identify collinearity/overfitting risks |
| Q3: inference | Sampling variability, confidence intervals, hypothesis tests, effect size, dependence, multiple comparisons | Explain why significance is not profitability, why correlated observations reduce independent information, and why repeated trials matter |
| Q3: temporal validation | Stationarity as an assumption, regime changes, lagged features, rolling-origin evaluation, overlapping labels | Trace every feature and label through time; defend split boundaries and limitations |

Use [MIT 18.05](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/) selectively for probability/inference and [ISLP](https://www.statlearning.com/) for regression, resampling, and regularization. Use [rolling-origin evaluation](https://otexts.com/fpp3/tscv.html) when designing temporal splits. These are reading targets, not instructions to complete three additional courses. Before advanced modeling, add a focused linear-algebra/derivative lesson if the diagnostic shows the need.

### Six-question diagnostic (taken during A-core)

Take it on the next quant-track day during A-core (plan v4.2). Attempt it without AI answers; then use errors to choose revision topics. Explain the reasoning, not just a number.

1. A price moves from 100 to 110 and then back to 100. What are its two simple returns and total compounded return? Why is adding the two returns misleading?
2. Operating margin rises from 20% to 25%. Distinguish percentage-point change from relative percentage change.
3. Suppose a toy alert has a 5% event base rate, detects 80% of events, and falsely flags 10% of non-events. Out of 1,000 cases, how would you estimate the fraction of alerts that are true events?
4. Two signals each have nonzero variance. What would positive covariance tell you, and what would it not prove about causality or diversification?
5. A June-quarter filing is published in August. Can its figures be used for a decision made in July? What timestamp and source evidence would you need?
6. You choose the best of 100 model variants using the same test period. Why is that period no longer an untouched estimate of generalization?

If questions 1-3 are difficult, add arithmetic/probability micro-lessons before Q1. If 4 is difficult, add covariance/vector/regression foundations before Q2. If 5-6 are difficult, revisit the temporal/evaluation contracts before looking at market results. There is no arbitrary score that certifies quant readiness.

## Data contract: what was knowable, when?

The following schema is proposed, not implemented. Separate concepts even if the first implementation stores a subset in a document manifest rather than on every vector record.

| Field or concept | Meaning and reason |
|---|---|
| Company/security identity | Stable entity identifier plus security mapping where needed; a current ticker alone is not historical identity |
| Document identity and version | Source URL, filing accession/version, content hash, parser version; retain amendments as separate source versions |
| Reported period | The accounting period described, not the date the market learned it |
| Acceptance/publication evidence | Original timestamp, timezone, origin, and confidence/limitations; do not infer publication from period end |
| First observed / ingested | When this system saw and stored the source; distinct from when it first became public |
| Availability policy | A documented earliest eligible research time, based on available evidence and conservative lag rules |
| Fact provenance | Raw value/text, normalized value, currency/scale, unit, period, entity, accounting basis, source span/page, extraction version, validation status |
| Market-data provenance | Vendor/license, snapshot, price adjustment convention, security/universe history, missing/delisting policy, trading calendar/timezone |
| Research-run identity | Dataset/code/config/model versions, feature definitions, cutoffs, trial log, output hashes, and caveats |

The [SEC API guide](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) covers submissions and XBRL data. The [SEC FAQ](https://www.sec.gov/about/webmaster-frequently-asked-questions) distinguishes filing acceptance from website availability and documents fair-access requirements. Follow the current declared-user-agent/rate policy when ingestion is implemented. Do not treat the latest company-facts response as an automatically point-in-time historical dataset.

### Worked timing example: synthetic, not a real company

A fictional company reports a quarter ending 30 June. The filing is accepted on 5 August at 16:20 New York time. A decision at noon on 5 August cannot use it. A later decision also needs a defined availability policy: acceptance is evidence about filing processing, not exact public visibility. If precise public availability is unknown, record that limitation and use a defensible conservative lag.

If a strategy requires a tradable price after the information becomes eligible, its simulation must also respect the exchange calendar and chosen execution convention. It cannot buy at the same day's closing price merely because the document describes that day. An amendment published on 10 September must not silently alter the feature used in an August experiment.

An as-of filter must be applied in retrieval, structured-feature joins, caches, and replay. Correctly filtering the prompt while joining features from a latest-data table still leaks. Unknown timestamps should fail eligibility by default for historical claims; an explicit alternative may be studied as a sensitivity analysis, not silently assumed.

## First experiment contract

Candidate question: "Within a defined sample, is source-verified revenue growth associated with subsequent benchmark-relative returns?" This is a proposed learning question, not a recommended trading strategy. Revenue growth is not analyst surprise, and association is not causation.

Before reading test results, the learner writes:

1. **Question and unit:** what counts as one observation, which company/security universe is used, and what economic mechanism is being hypothesized?
2. **Data feasibility:** can sources be used legally, reproduced, and dated? Are historical membership and delisted securities available? If not, what narrower statement is supported?
3. **Feature:** exact financial periods, normalization, availability, and missing-value policy. Preserve raw values and evidence so a calculation can be audited.
4. **Target:** return definition, benchmark, horizon, and earliest permitted execution/measurement time. Define whether this is prediction, event association, or portfolio simulation.
5. **Baseline:** a simple non-LLM predictor plus a no-skill baseline. If economic simulation is included, define a benchmark and no-trade comparison separately.
6. **Splits:** chronological development/validation/final-test boundaries, overlapping-label policy, and how many independent events remain. Preprocessing learns only from training data.
7. **Selection policy:** what is tuned on development data and how trials are logged. Freeze configuration before the final holdout; label later reuse as exploratory.
8. **Metrics and uncertainty:** a primary predictive metric appropriate to the task; economic metrics only under declared costs/exposure rules. Report sample size, subperiods, uncertainty method, and failure cases.
9. **Decision rule:** what result would reject the idea, what would justify more study, and what remains unproven even after a positive result?

A baseline of no predictive value may win. That is an acceptable outcome if the learner can reproduce the result and explain why the more complex model did not help. Two or three documents are enough for parsing fixtures, not this inference.

## Research validity: required failure demonstrations

Use synthetic fixtures to demonstrate the first failures safely. Later test the same contracts on a licensed historical sample. Never tune a real strategy merely to make the final chart look attractive.

| Failure | How the result becomes misleading | Required check or limitation |
|---|---|---|
| Look-ahead in data | A later filing/amendment, final bar, or full-sample transform affects an earlier decision | As-of assertions; train-only preprocessing; explicit feature/label timing |
| Historical LLM knowledge | Model parameters may contain later events even when retrieved documents are filtered | Record model temporal limits/unknowns; deterministic baseline; prospective evaluation before predictive claims |
| Survivorship/selection bias | Only today's successful/listed firms or easy-to-parse documents enter the sample | Point-in-time universe if available; exclusions/delistings log; narrow claims when unavailable |
| Overlapping labels | Training targets incorporate prices from a validation/test interval | Exclude crossing label intervals; justify any gap from the prediction horizon and information flow |
| Repeated testing | Best of many variants is presented as if it were the only hypothesis | Full trial register; frozen final test; distinguish exploratory from confirmatory results |
| Cost/implementation bias | Gross returns assume free, instant, infinitely liquid execution | Fees/spread/slippage/turnover and timing assumptions; sensitivity checks; no scalability claim |
| Financial extraction error | Correct quote, wrong unit, period, basis, or company | Fact-level ground truth, deterministic consistency checks, abstention, error examples |
| Benchmark/metric mismatch | A predictive metric is called profit or a return uses inconsistent funding/adjustments | Declare objective, denominator, exposure, benchmark, frequency, and price convention |

[Bailey et al.](https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf) explain the multiple-trial overfitting problem. The financial-LLM studies [Kong et al.](https://arxiv.org/abs/2602.14233) and [Glasserman and Lin](https://arxiv.org/abs/2309.17322) motivate explicit bias checks, including historical model contamination. The curriculum does not assume that masking a company name, setting an as-of prompt, or choosing a model with an uncertain cutoff eliminates that risk.

## Interview preparation tied to earned evidence

These are planned prompts and answer outlines. Detailed teaching lessons must add mechanics, numerical examples, trade-offs, failure diagnosis, model answers, and follow-ups before each feature. Move concepts into `coursera_notes/interview_questions.md` only after they have been taught/reviewed; do not turn this design into invented project experience.

### A/B: "Why does source metadata matter in a financial RAG system?"

Answer outline: source identity supports traceability; entity/period/unit metadata prevents semantic confusion; versions and availability constraints control which evidence can be used. A citation proves location, not correctness or historical eligibility. Application-side filters enforce scope before the model sees the evidence.

Follow-ups: What if availability is unknown? How do amendments affect a historical answer? Why is ingestion time not publication time? Which parts belong on chunks versus a document manifest?

### Q: "Your backtest has a high Sharpe ratio. Why might it be wrong?"

Answer outline: inspect information timing, sample/universe selection, preprocessing, overlapping labels, repeated trials, execution/cost assumptions, and historical LLM knowledge before interpreting the metric. Check sample size, serial dependence, subperiod stability, and whether the final test was actually untouched. A strong historical ratio alone is insufficient evidence of a deployable edge.

Follow-ups: What changes for overlapping five-day returns? What if the model was trained after the test period? What assumptions justify the annualization method? How would a negative finding still make a good project story?

### Q/D: "Why use AI if deterministic code is more reliable?"

Answer outline: language models help interpret variable document language and propose structured facts or draft cited explanations. Code validates and computes well-defined quantities. Compare with structured-data and simple text baselines; add an LLM only where measured benefits justify cost and failure risk.

Follow-ups: Can a schema guarantee a correct financial number? How is a text-feature model evaluated independently of retrieval? What can the application safely do when validation fails?

### C/E/F: "How would you reproduce a research answer six months later?"

Answer outline: preserve permitted raw-source snapshots, document/data versions, as-of policy, feature definitions, code/configuration/model identifiers, recorded outputs, and the experiment manifest. Replay deterministic components exactly where feasible. A live hosted model may change or be nondeterministic, so distinguish recorded-output replay from identical future model generation.

Follow-ups: What belongs in a cache key? How do you retain citations after re-chunking? What happens if a market-data license prevents redistribution? How does approval survive resume without granting new authority?

## Notes and revision sequence

These are planned topics, not a claim that lesson files already exist:

1. Existing chunking/source-metadata lesson, then overlap and provenance changes in small exercises.
2. Embeddings, index persistence, exact versus approximate retrieval, and temporal/metadata filtering.
3. Financial fact validation, retrieval/answer evaluation, hybrid search, and citations.
4. Returns, compounding, units, basic market mechanics, and deterministic risk calculations.
5. Probability, covariance/regression, sampling uncertainty, and baseline models.
6. Point-in-time datasets, experiment design, chronological validation, and financial-LLM contamination.
7. Deeper linear algebra/calculus/optimization, time-series and panel models, statistical learning, and stochastic-process foundations through Sprint R research tasks.
8. Asset pricing/factor risk, covariance estimation, constrained portfolio construction, costs, replication, and an independent research extension.
9. Service boundaries, reproducibility, safe research tools, recovery, and deployment as supporting work in the main plan.

Old labs are gap tools: manual similarity for forgotten vector math; Chroma integration/review for an API/persistence gap; employee-search for exact filters and metadata; food-RAG for hard constraints and evidence-bounded answers. No wholesale restart. Required certificate assessments remain separately pending until verified complete.

For every lesson, ask the learner to explain one failure from memory and implement one changed requirement. Later portfolio stories should use the structure: problem -> own implementation -> measured evidence -> failure -> revision -> remaining limitation. The two-week goal is an early foundation, not completion of this entire design.
