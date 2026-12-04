# Job-Focused Notes: RAG and Agentic AI

Last curated: 9 August 2026

This is a living technical reference for interviews and the financial-document portfolio project. It intentionally omits repetitive course material and labels concepts that are not yet implemented.

## 1. Current project reality

Implemented:

- Python/Pydantic models for documents and earnings extraction.
- Direct Gemini structured output.
- Fake valid, malformed, and fabricated-evidence scenarios.
- Verbatim evidence-substring validation.
- Basic paragraph chunking and an augmented prompt builder.
- Course-level LangChain and LlamaIndex practice scripts.

Not yet implemented in the main package:

- Embeddings, vector search, retrieval, hybrid search, reranking, and citations.
- Evaluation harness and versioned golden cases.
- FastAPI, persistence, background ingestion, observability, and deployment.
- Production tools/agents, LangGraph state, and MCP.

Interview rule: describe this as a prototype with a measured roadmap. Never claim the application is production RAG before those capabilities exist.

## 2. LLM application boundaries

An LLM is a probabilistic dependency. Reliable applications place deterministic boundaries around it:

- Input validation and size limits.
- Structured outputs or tool schemas.
- Application-side authorization and business rules.
- Timeouts, bounded retries, concurrency limits, and fallbacks.
- Evaluation datasets and release thresholds.
- Logs, traces, metrics, cost accounting, and incident handling.

Structured output constrains shape and types. It does not prove correctness, source support, authorization, or safe intent.

Temperature zero or greedy decoding can reduce sampling variability, but identical outputs are not universally guaranteed across providers, infrastructure, model versions, or tie-breaking behavior.

## 3. Prompting, long context, RAG, and fine-tuning

Use prompting when the model already has the required capability and only task instructions, examples, or output constraints are missing.

Use long context when the corpus is small, changes slowly during a request, fits comfortably inside the context window, and repeated retrieval infrastructure would add little value. Evaluate lost-in-the-middle behavior and token cost.

Use RAG when knowledge is private, dynamic, too large for each prompt, requires access control, or needs source attribution. RAG can improve grounding by supplying evidence; it does not guarantee factual answers.

Use fine-tuning when repeated examples should change behavior, style, domain patterns, or task performance. Fine-tuning is not the normal way to keep frequently changing facts current.

Use tools when the system must query an authoritative live system, perform deterministic computation, or take an action.

## 4. RAG pipeline

Offline ingestion:

1. Acquire and authorize the source.
2. Parse text, tables, and layout while preserving provenance.
3. Normalize and deduplicate.
4. Chunk with stable document/chunk IDs and metadata.
5. Compute embeddings.
6. Write vectors, searchable text, and metadata to durable storage.
7. Record parser/embedding versions so re-indexing is reproducible.

Online query:

1. Authenticate and apply access filters.
2. Normalize or rewrite the query only when measured useful.
3. Retrieve dense and/or sparse candidates.
4. Fuse and optionally rerank candidates.
5. Enforce a context/token budget.
6. Generate or extract with a clear refusal instruction.
7. Return stable citations.
8. Validate output and citation support.
9. Trace latency, retrieval results, model usage, and errors safely.

Retrieval makes candidate evidence available. The generator can still ignore, distort, or combine it incorrectly.

### How vector databases power RAG

The vector database is the retrieval backbone, not the entire RAG application:

```text
offline: source -> parse/chunk -> embed with model M -> store vectors + text + metadata
online:  query -> embed with the same model M -> filter eligible records -> ANN search
         -> return candidate text -> application builds the augmented prompt -> LLM responds
```

- A collection-owned embedding function can embed both documents and text queries consistently. External embedding is also valid, but the application must keep the model, dimensions, and preprocessing aligned for both sides.
- The vector database commonly handles embedding (when configured), vector storage, metadata/document filtering, nearest-neighbor retrieval, and returning the matched content.
- Chunking, provenance-aware parsing, prompt assembly, authorization/business rules, reranking, refusal logic, and LLM integration normally remain outside the database or are handled by surrounding application/framework code.
- Common failure boundaries are mismatched embedding models, poor chunk sizes, stale embeddings after data/model/metric changes, and assuming that a retrieved chunk is automatically a correct answer. Retrieval quality and answer/citation quality require separate evaluation.

Memory hook: **the vector database finds candidate evidence; the application decides how to use it; the LLM writes the response.**

## 5. Chunking and metadata

Chunking is an evaluation problem, not a universal character-count rule.

- Small chunks improve match specificity but may lose context.
- Large chunks preserve context but can dilute similarity and waste tokens.
- Overlap can preserve continuity but increases storage and duplicate retrieval.
- Structure-aware chunking should preserve headings, tables, lists, and page/source identity.
- Parent-child retrieval can search small child chunks and return a larger parent context.

For financial documents, useful metadata includes company, filing/report type, reporting period, source URL, page, section, document ID, chunk ID, access scope, parser version, and ingestion timestamp.

Current code limitation: `chunk_overlap` is accepted but unused, and long paragraphs may exceed the requested size. This must be fixed and tested before describing the splitter as production-ready.

## 6. Embeddings, vector databases, and search

Embeddings map inputs into vectors where distance approximates model-learned similarity.

- Cosine similarity compares direction and ignores magnitude.
- Dot product is equivalent to cosine for normalized vectors and may be used by a model/index by design.
- Euclidean distance measures geometric distance; smaller is closer.

Do not select a metric from memory alone. Use the embedding model's recommendation and the vector store/index configuration.

Vector index concepts:

- Exact search compares every vector and is simple but expensive at scale.
- Approximate nearest-neighbor indexes trade some recall for latency and scale.
- HNSW provides tunable construction/search parameters and memory/recall trade-offs.
- Metadata filters must be applied correctly for tenancy, authorization, document type, and time.

Classify vector-search technology along independent axes rather than treating them as one list of mutually exclusive database types:

- Product form: vector-search library/index, dedicated vector database, or general-purpose database with vector support.
- Storage: memory-resident, disk-backed, or a tiered combination.
- Deployment: embedded/single-node, distributed, or managed service.
- Data model: vector-centric, relational plus vectors, graph plus vectors, or another domain model.

These axes overlap. A distributed system may also be disk-backed, graph-oriented, and capable of vector search. FAISS, Annoy, and ScaNN are primarily search/index libraries rather than full databases. A database adds responsibilities such as persistence, CRUD, metadata filtering, concurrency, networking, backup/recovery, and operational management. PostgreSQL uses `pgvector`, not the geospatial `PostGIS` extension, for embedding similarity search. TorchServe is a model-serving system, not a vector database.

Common vector-search applications include semantic document retrieval for RAG, image/audio similarity, duplicate detection, clustering, anomaly candidate retrieval, and recommendation candidate generation. Keep the component boundary explicit:

`embedding/feature model -> vector index or database -> nearest candidates -> filters/reranker/business rules -> application result`

The embedding model performs feature extraction; the vector database stores and searches its output. A recommendation system still needs user/item modeling, eligibility filters, ranking, diversity, and business rules. A vector database can support video summarization by finding or clustering relevant frames, but it does not itself summarize video. Geospatial indexes such as R-trees and quadtrees operate on coordinates and shapes and are conceptually distinct from high-dimensional embedding search, although one application can combine both. Autoscaling, caching, profile management, SEO, and lower cloud cost are general system capabilities rather than automatic properties of vector databases.

Chroma and FAISS are useful learning/local tools. PostgreSQL plus pgvector is a strong portfolio choice because it combines durable relational metadata, filters, and vector search. The choice still needs measured latency, scale, and operational reasoning.

Chroma course mental model:

- A collection is Chroma's fundamental storage and query unit. A record has a unique string ID and may contain an embedding, document, metadata, or a reference to externally stored content.
- A collection can own an embedding function. When documents or text queries are supplied, that function creates embeddings consistently; otherwise the application must supply document and query embeddings itself.
- `add` inserts records, `update` changes existing records, and `upsert` inserts or updates. `query` performs nearest-neighbor ranking, while `get` retrieves by IDs or filters without similarity ranking.
- Metadata filtering uses `where`. Document-content filtering uses `where_document`; in the classic query API this includes case-sensitive contains/not-contains and regex operations rather than fuzzy spelling similarity.
- Python supports ephemeral in-memory and local persistent clients. HTTP/async HTTP clients connect to a separate server, and CloudClient connects to Chroma Cloud. These are more precise choices than a two-mode “standalone versus client-server” model.
- Single-node Chroma uses HNSW for approximate nearest-neighbor search. Its default space is squared L2; cosine and inner product are configurable. The metric must match the embedding function's supported/recommended space.
- HNSW is approximate, so it trades retrieval quality for speed. At query time, a larger `ef_search` explores more candidates and usually improves recall, but increases latency. During indexing, a larger `ef_construction` builds a better-connected search graph and can improve later recall, but increases build time and temporary resource use. Parameters controlling graph connections, such as `max_neighbors`/`M`, more directly increase persistent index memory. Because approximate search can miss a true nearest neighbor, compare it with exact search or a labeled query set using metrics such as recall@k.
- HNSW lifecycle: the initial bulk graph is normally built once for an index version, while later inserts or updates require additional indexing work. `ef_search` affects every query, and the graph consumes memory while loaded. Exact-search or labeled-query evaluation runs offline initially and again after material changes to the embedding model, chunking, distance metric, index settings, filters, or data distribution; it is not run for every user request.
- Chroma can store documents and offers dense, sparse, full-text/regex, metadata-filtered, and multimodal retrieval features. The embedding or multimodal model creates representations; the database stores, filters, indexes, and searches them.

#### Chroma collection and record operations

A collection is both a data container and an index/embedding configuration boundary. Keep collection-level operations separate from record-level operations:

| Scope | Operation | Meaning |
| --- | --- | --- |
| Collection | `create_collection` | Create a new named container with metadata, embedding configuration, and distance/index settings. |
| Collection | `get_collection` | Open an existing container; it does not retrieve its records. |
| Collection | `modify` | Change mutable collection properties such as its name or descriptive metadata. Verify the installed Chroma version's exact signature. |
| Record | `add` | Insert new IDs with aligned documents, metadata, and optionally supplied embeddings. |
| Record | `get` | Retrieve records by IDs or filters without similarity ranking. It returns a dictionary and normally omits embeddings unless `include=["embeddings"]` is requested. |
| Record | `update` | Change existing records by ID. If document text changes and Chroma owns the embedding function, the record must be re-embedded to keep text and vector geometry aligned. |
| Record | `delete` | Remove records by IDs and/or filters. Inspect the intended matches with `get` first and enforce the caller's authorization scope before deleting. |

Changing the embedding model, vector dimensionality, or distance metric is not an ordinary metadata edit. Create a new compatible collection and re-embed/re-index the records; the course may call this cloning, but the exact clone API is version-sensitive and the operation can be expensive for large collections. Collection metadata is descriptive bookkeeping, not the same as per-record metadata used by `where` filters.

### Chroma filtering: decide eligibility before ranking similarity

The durable mental model is: **a filter defines which records are allowed to compete; a vector query ranks the eligible records by similarity**. Filtering and similarity search answer different questions:

| Question | Chroma input | What it does |
| --- | --- | --- |
| “Which records have these known facts?” | `where` | Matches structured metadata such as company, year, document type, or access scope. |
| “Which documents literally contain these characters?” | `where_document` | Matches document text using case-sensitive contains/not-contains or regex rules. |
| “Which documents mean something similar to this?” | `query_texts` or `query_embeddings` | Runs vector similarity search and returns a ranking. |
| “How many ranked matches should I return?” | `n_results` | Limits the number of results from `query`. |

`get` retrieves matching records by ID or filter without similarity ranking. `query` performs similarity ranking and can apply the same metadata and document constraints. From the application's point of view:

`metadata eligibility + literal-text eligibility -> vector similarity ranking -> top n_results`

Example:

```python
results = collection.query(
    query_texts=["quarterly revenue outlook"],
    n_results=5,
    where={
        "$and": [
            {"company": "Acme"},
            {"year": {"$gte": 2025}},
            {"access_scope": "analyst"},
        ]
    },
    where_document={"$contains": "guidance"},
)
```

Read it in English: among Acme records from 2025 onward that the analyst scope may access and that literally contain lowercase `guidance`, return the five records most semantically similar to “quarterly revenue outlook.” The filter does not itself calculate semantic similarity.

Metadata operators used inside `where`:

- Comparison: `$eq`, `$ne`, `$gt`, `$gte`, `$lt`, and `$lte`. Writing `{"company": "Acme"}` is shorthand for `{"company": {"$eq": "Acme"}}`.
- Membership: `$in` and `$nin`, for example `{"report_type": {"$in": ["10-K", "10-Q"]}}`.
- Logic: `$and` requires every child condition; `$or` requires at least one. Translate a complex filter into an English sentence before coding it.
- Current Chroma versions also allow homogeneous array metadata and use `$contains`/`$not_contains` to test array membership. This is distinct from using the same operator names with `where_document` to inspect document text.

Document operators used inside `where_document` include `$contains`, `$not_contains`, `$regex`, and `$not_regex`; logical `$and` and `$or` can combine them. This search is literal and case-sensitive: `pandas` and `Pandas` are different. It is not fuzzy search, stemming, or semantic retrieval.

Important failure cases:

- Inconsistent metadata types break reliable comparisons: keep a field consistently numeric, boolean, or string rather than mixing types.
- `$nin` can include records where the metadata key is absent, so do not mistake it for proof that a field exists.
- A restrictive filter can hide the best semantic result; evaluate filtered retrieval with realistic queries.
- Metadata supplied by a user is not authorization. The application must derive tenant and access filters from trusted identity and policy data and apply them during retrieval.
- `where_document` is useful for exact phrases and identifiers but can miss capitalization or wording variants. Use vector search when the requirement is meaning rather than literal text.
- The course shows filtering with destructive operations such as `delete`; inspect the matches with `get` first and verify the installed Chroma version's API before deleting.

Memory hook: **Facts -> `where`; words -> `where_document`; meaning -> `query_texts`; quantity -> `n_results`.**

Quick recall checks:

- “Only Apple 10-K filings from 2025” -> metadata `where`.
- “Must literally contain `material weakness`” -> `where_document`.
- “Find passages discussing liquidity risk even if they use different wording” -> vector `query_texts`, optionally narrowed with filters.

### Chroma similarity search and HNSW: search the neighborhood, not every vector

The durable separation is:

- The **embedding model creates the geometry**: it decides where meanings appear in vector space.
- The **distance metric defines “near”**: cosine, squared L2, or inner product determines how two vectors are compared.
- The **vector index accelerates the search**: it tries to find nearby vectors without comparing the query with every stored vector.
- Filters restrict eligibility; they do not repair the embedding geometry or calculate similarity.

An exact or brute-force search compares the query with every stored vector and returns the true nearest neighbors for the chosen embeddings and metric. Approximate nearest-neighbor (ANN) search examines only promising parts of the index. It is faster at scale, but it may miss a true nearest neighbor. “Approximate” describes the search procedure, not the embeddings themselves.

#### HNSW mental model

HNSW is like a road system built over vector space:

- Sparse upper layers are highways that make large jumps across the dataset.
- Denser lower layers are local streets used to refine the search.
- Nearby vectors are connected as graph neighbors.
- A query enters at an upper layer, follows connections that move closer to the query, descends layer by layer, and returns the best candidates it explored.

This avoids a full scan, but the graph path is approximate. A potentially better neighbor may exist in a region the search did not explore.

Current deployment boundary: single-node Chroma uses HNSW. Current distributed Chroma and Chroma Cloud use SPANN, so the course statement that HNSW is Chroma's sole index is not universally true across deployments and versions.

#### What happens during a Chroma query

```python
results = collection.query(
    query_texts=["quarterly liquidity risk"],
    n_results=5,
    where={"company": "Acme"},
)
```

Conceptually:

`query text -> collection embedding function -> query vector -> eligible records -> ANN search using the collection metric -> nearest results and distances`

Important API details:

- `query_texts` is a list because `query` supports batching, even when there is only one query.
- If the collection has an embedding function, Chroma embeds `query_texts`. Otherwise, provide `query_embeddings` yourself.
- A supplied query embedding must have the same number of dimensions as the stored embeddings.
- `n_results` means the maximum results per input query; the current default is 10.
- Query results are nested by input query. For one query, the first result list is accessed through values such as `results["ids"][0]` and `results["distances"][0]`.
- `query` returns ranked neighbors. `get` retrieves records without similarity ranking.

Chroma returns **distances**, so lower means nearer for its supported spaces:

| `space` | Distance returned conceptually | Interpretation |
| --- | --- | --- |
| `l2` | Squared Euclidean distance | Smaller absolute geometric separation is closer; this is the single-node default. |
| `cosine` | `1 - cosine_similarity` | Smaller angular difference is closer; useful when direction matters more than magnitude. |
| `ip` | `1 - dot_product` | Lower represents a larger dot product; magnitude can affect ranking. |

A distance is not a probability or calibrated confidence score. Do not assume that `0.2` means “80% relevant,” and do not compare raw distances across different embedding models, metrics, or index configurations without validation.

#### HNSW controls and when their costs occur

| Setting | Primary stage | Increasing it usually does | Main cost |
| --- | --- | --- | --- |
| `ef_search` | Every nearest-neighbor query | Explores more candidates and usually improves ANN recall | Higher query latency and computation |
| `ef_construction` | Initial construction and later insert indexing | Considers more neighbor candidates and usually builds a higher-quality graph | More indexing time and temporary resources |
| `max_neighbors` | Graph construction and storage | Creates a denser, better-connected graph | More build time and persistent index memory |

The initial graph is usually built once for a collection/index version, but new or updated embeddings still need indexing. `ef_search` is paid on every vector query. The graph consumes memory while it is loaded. Do not maximize all three settings automatically; tune them against measured retrieval quality, latency, build time, and memory.

Use the installed Chroma version's configuration API. In the current Python API, a representative setup is:

```python
collection = client.create_collection(
    name="reports",
    embedding_function=embedding_function,
    configuration={
        "hnsw": {
            "space": "cosine",
            "ef_search": 100,
            "ef_construction": 100,
            "max_neighbors": 16,
        }
    },
)
```

The metric must be supported by and appropriate for the embedding function. Changing the embedding model, dimensionality, or metric creates a new index-compatibility boundary and commonly requires re-embedding and rebuilding rather than mixing incompatible vectors.

#### Diagnose bad retrieval before tuning HNSW

In the reading, `polar bear` incorrectly retrieves a document about the Polars Python library. Several components could cause such a result:

1. The embedding model may place `polar` and `polars` too close in this context.
2. The dataset or chunk text may not give the intended animal meaning enough evidence.
3. ANN search may miss a better indexed neighbor.
4. The query may be underspecified, or an eligibility filter may be missing.

Useful remedies include adding query context, applying trusted metadata filters, using literal inclusion/exclusion only when appropriate, trying a better-suited embedding model, retrieving more candidates, or reranking. Raising `ef_search` helps only when ANN traversal is the problem. Compare ANN results with an exact-search baseline to isolate index recall from embedding or data-quality failures.

Evaluate two different questions separately:

- **ANN recall@k against exact search:** did the index find the true nearest vectors for the existing embeddings and metric?
- **Retrieval relevance on labeled queries:** are those neighbors actually useful for the user's question?

Also measure query latency (including tail latency), index-build time, and memory. Re-evaluate after material changes to embeddings, chunking, filters, distance metric, index settings, or data distribution—not on every user request.

Memory hook: **the model draws the map, the metric defines closeness, HNSW builds the roads, and the query travels those roads.**

Quick recall checks:

- Which HNSW setting is paid directly on every search? -> `ef_search`.
- Can higher `ef_search` fix a poor embedding model? -> No; it only explores the existing vector geometry more thoroughly.
- Why can approximate search miss the nearest item? -> It explores a graph-guided subset rather than every vector.
- Does a lower Chroma distance prove the document answers the question? -> No; it only means closer under the configured model and metric.

Do not treat a collection as identical to a relational table: it also carries vector-index and embedding-function configuration. Do not retain unbenchmarked performance claims such as a universal “3–5x” Rust speedup; performance depends on workload, deployment, versions, and configuration.

## 7. Hybrid retrieval and reranking

Dense retrieval is good at semantic similarity. Sparse retrieval such as BM25 is good at exact phrases, identifiers, names, codes, and rare terms. Financial-document search often needs both.

A common pipeline is:

`dense candidates + sparse candidates -> rank fusion -> metadata/security filters -> reranker -> context budget`

Reciprocal-rank fusion is a simple score-independent way to combine ranked lists. A cross-encoder reranker can improve final relevance but adds latency and cost. Measure the delta before keeping it.

Top-k is not “higher is better.” Increasing k can improve recall while reducing precision, increasing cost, and worsening lost-in-the-middle effects.

## 8. RAG evaluation

Create the evaluation set before extensive tuning so changes are compared against a stable baseline.

Retrieval metrics:

- Recall@k: whether the relevant source appears in the first k results.
- Precision@k: how many of the first k results are relevant.
- Mean reciprocal rank: how early the first relevant result appears.
- nDCG: useful when relevance is graded rather than binary.
- Filter/access correctness and no-result behavior.

Generation/application metrics:

- Answer correctness against expected facts.
- Citation correctness/support.
- Faithfulness or groundedness.
- Refusal accuracy when evidence is insufficient.
- Schema/tool-call success.
- Latency, tokens, cost, retries, and error rate.

Use deterministic graders where possible. LLM-as-judge is useful for nuanced quality but has bias, variance, prompt sensitivity, and model-version drift; calibrate it against human labels and retain representative manual review.

An eval set should include happy paths, missing answers, conflicts, ambiguous periods, units, exact IDs, table-derived facts, prompt injection in sources, long documents, duplicates, access-controlled content, and provider failures.

## 9. Evidence and citations

A returned source document is not proof that the answer is supported.

Useful citation checks include:

- The document/chunk identifier resolves to the original source.
- The cited span contains the claimed company, period, metric, value, and unit.
- The citation supports the wording of the answer rather than merely sharing a topic.
- Multiple claims have appropriately scoped citations.
- Conflicting evidence is surfaced rather than silently selected.

The current substring verifier is a first guard. It detects fabricated quotes, but can accept a real quote paired with an incorrect parsed value or period. Add claim-to-evidence consistency tests.

## 10. LangChain and LlamaIndex

LangChain provides composable runnables, model/tool adapters, retrievers, and broader orchestration. LCEL makes dataflow explicit with runnables and pipe composition.

LlamaIndex centers on data ingestion, nodes, indexes, retrieval, and response synthesis. Its high-level query/chat engines are useful for rapid retrieval prototypes.

Framework choice should follow the use case, team experience, debuggability, version stability, and operational needs. Frameworks do not remove the need for evaluation, security, observability, or application boundaries.

Course APIs may be legacy. Learn the concept, confirm the current official API before implementing, and isolate framework-specific code behind project interfaces.

## 11. Tools, workflows, and agents

A tool schema describes an operation and its arguments. The model can propose a call, but application code must:

- Authenticate the user and authorize the operation.
- Validate arguments and resource scope.
- Enforce allowlists, budgets, timeouts, and rate limits.
- Handle retries and idempotency based on side effects.
- Sanitize or constrain tool outputs.
- Record an audit event.
- Require approval for consequential actions.

Use a deterministic workflow when steps and branches are known. Use an agent when dynamic selection among constrained actions provides measured value. Start with the simplest solution and add agentic complexity only when it improves outcomes.

Agent termination requires explicit success/failure states plus maximum steps, time, tokens, and tool-call budgets. A prompt saying “stop when done” is not a control.

## 12. LangGraph and state

LangGraph is useful when an application benefits from explicit state, branching, cycles, checkpointing, recovery, interrupts, or human approval.

A financial research workflow might use:

`interpret -> retrieve -> calculate -> draft -> validate -> approve -> finish`

State should contain only what downstream nodes need, with clear ownership and update rules. Test individual nodes, routing conditions, terminal states, replay behavior, and denied tool calls.

Do not use a graph to hide a simple three-step function. Compare the direct Python implementation with the graph and keep the framework only if it improves control or maintainability.

## 13. MCP

MCP standardizes how hosts/clients discover and invoke server-provided tools, resources, and prompts. It is an integration protocol, not an authorization or trust boundary.

Security concerns include token theft/passthrough, confused-deputy attacks, malicious metadata, excessive tool permissions, local-server compromise, SSRF, data exfiltration, and indirect prompt injection.

Use least privilege, explicit consent, audience-bound tokens, secure storage, HTTPS/transport controls, validated redirect URIs, no token passthrough, and strong separation between model input and authorization decisions.

For the portfolio, one read-only MCP capability with denied-case tests is more credible than a wide tool surface.

## 14. FastAPI and reliability

Recommended service boundary:

- Typed request/response models.
- Thin endpoint handlers calling domain services.
- Provider adapters for model, embedding, and storage dependencies.
- Async only for genuine I/O concurrency.
- Explicit timeouts, bounded retries with jitter, circuit/bulkhead thinking, and backpressure.
- Idempotency for retried ingestion/actions.
- Background processing for long ingestion.
- Unit tests without network calls; integration/contract tests for boundaries.

Streaming improves perceived latency but complicates error semantics, moderation, cancellation, tracing, and clients. Use it only if the product needs it.

## 15. Observability and cost

Trace the full request with correlated spans for retrieval, reranking, model calls, tool calls, and validation. OpenTelemetry GenAI conventions provide common attribute names, but semantic conventions evolve; pin and document what is emitted.

Useful signals:

- Request count, latency percentiles, errors, retries, and timeouts.
- Model/provider, token usage, estimated cost, and cache behavior.
- Retrieved chunk IDs/scores and reranker decisions, subject to privacy controls.
- Tool name, result status, duration, and denied calls.
- Evaluation version and regression status.

Avoid logging secrets, raw credentials, or unnecessary sensitive prompts/documents.

Caching claims must be measured. Provider prompt caching depends on vendor rules and repeated prefixes. Semantic caching can return stale, incorrectly matched, or cross-user data; include tenant isolation, TTL, invalidation, similarity thresholds, and a bypass for sensitive/dynamic queries.

Self-hosted serving tools such as vLLM can improve throughput through techniques such as PagedAttention and continuous batching, but gains depend on model, hardware, workload, and configuration. Do not quote universal multipliers without a benchmark.

## 16. Security and governance

Map system threats to controls and tests using current NIST and OWASP guidance.

High-priority cases:

- Direct and indirect prompt injection.
- Sensitive information disclosure.
- Excessive agency and over-permissioned tools.
- Improper output handling.
- Supply-chain/model/parser dependencies.
- Data/vector poisoning.
- Unbounded token, tool, and compute consumption.
- Weak authentication/authorization and tenant filtering.

Governance evidence includes data provenance, retention/deletion, access control, evaluation coverage, human oversight, model/dependency versions, incident response, and change approval. For EU-facing work, understand current EU AI Act transparency and deployment obligations relevant to the use case; seek legal advice for actual compliance decisions.

## 17. Interview narrative for this project

Use this structure:

1. Problem: extract and answer questions over earnings documents with attributable evidence.
2. Constraint: model outputs are probabilistic and financial facts require exact period/value/unit support.
3. Current solution: typed extraction, direct structured output, and a first deterministic evidence check.
4. Discovered limitation: source presence is weaker than claim support; the main package also lacks real retrieval.
5. Next measured step: build retrievable stable chunks, evaluate recall@k/citations, then expose a reliable API.
6. Production path: safe tools, traces, security tests, Docker deployment, and release thresholds.

This is stronger than claiming a finished production system because it shows accurate engineering judgment and a disciplined path from prototype to reliable service.

## Primary references

- NIST Generative AI Profile: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf
- OWASP Top 10 for LLM/GenAI Applications: https://genai.owasp.org/llm-top-10/
- MCP Security Best Practices: https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices
- OpenTelemetry GenAI semantic conventions: https://opentelemetry.io/docs/specs/semconv/registry/attributes/gen-ai/
- Google Cloud generative AI application lifecycle: https://docs.cloud.google.com/docs/ai-ml/generative-ai/develop-generative-ai-application
- Anthropic agent design and evaluation: https://www.anthropic.com/engineering/building-effective-agents and https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
