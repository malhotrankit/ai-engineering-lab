# Chunking and Source Metadata for Financial-Document RAG

Last reviewed: 12 September 2026

## What this lesson is for

Chunking decides what the retriever is allowed to find. Source metadata decides
whether a retrieved passage can be filtered, traced, updated, and cited. These
are ingestion decisions, but their consequences appear later as retrieval
misses, unsupported answers, broken citations, stale records, and access-control
failures.

The mental model is a set of labelled evidence cards:

- A chunk is one card containing enough related text to answer a focused
  question.
- Metadata is the label that says exactly where that card came from and how it
  may be used.
- An embedding is an address derived from the card's meaning. It is not the
  card's evidence or provenance.

The target is not “make every chunk the same length.” The target is “produce
retrievable, self-contained evidence units whose origin remains verifiable.”

## Where chunking fits

```text
authorised source
      |
      v
parse pages/layout  ->  normalise carefully  ->  identify sections/tables
      |                                                |
      +---------------- provenance --------------------+
                                                       v
                                           split into labelled chunks
                                                       |
                                                       v
                                             embed and persist
                                                       |
query -> trusted metadata filter -> similarity search -> ranked candidates
                                                       |
                                                       v
                                          context + citations -> model
```

Chunking occurs after parsing because a splitter cannot preserve a page, table,
or heading that the parser has already discarded. It occurs before embedding
because the embedding model produces one vector for each input unit. If an
input contains many unrelated topics, its single vector is a compromise between
them.

Metadata starts at the source boundary. Page and source information should be
attached while parsing and propagated into every derived chunk. Trying to infer
page numbers after joining a whole PDF into one string is unreliable.

## The chunking contract

A useful splitter has an explicit contract. For this project, distinguish these
properties:

1. **Coverage:** meaningful source text is not silently lost.
2. **Order:** content remains in source order.
3. **Bounded size:** each chunk respects the configured measurement limit,
   except only where the contract explicitly permits an unavoidable fallback.
4. **Boundary preference:** prefer sections, paragraphs, lines, sentences, and
   words before cutting at an arbitrary character or token.
5. **Overlap semantics:** adjacent chunks repeat a controlled amount of context
   when overlap is enabled.
6. **Determinism:** the same source, normalisation, configuration, and code
   version produce the same chunk sequence.
7. **Provenance:** every chunk retains enough metadata to locate its source.

These properties need tests. A function can return plausible-looking chunks
while dropping one word at every boundary or ignoring its overlap argument.

### Inputs and outputs

The current project accepts raw `text`, a character `chunk_size`, and a
`chunk_overlap`, then returns `list[str]`. That is a useful first teaching
surface, but it cannot yet carry provenance.

A later ingestion boundary will need an input containing source/page metadata
and an output containing typed chunks. Conceptually:

```text
input page
  content + document identity + source location + page identity

output chunk
  stable chunk identity + content + source metadata + chunking metadata
```

This is a proposed direction, not an implemented project feature.

## Characters, tokens, words, and model limits

`len(text)` measures Python characters, not model tokens. The two answer
different engineering questions.

### Character-sized chunks

Advantages:

- deterministic and dependency-free;
- easy to inspect and unit-test;
- suitable for learning the splitting mechanics;
- independent of one model provider.

Limitations:

- characters do not map to a fixed number of tokens;
- languages, numbers, punctuation, and unusual identifiers tokenize
  differently;
- a character limit cannot by itself guarantee an embedding or generation
  context limit.

### Token-sized chunks

Advantages:

- directly controls the input budget for a chosen tokenizer/model;
- makes truncation risk and context cost easier to estimate;
- useful when operating close to a hard model limit.

Limitations:

- the result is tokenizer- and often model-version-specific;
- token boundaries do not automatically preserve sentences, rows, or sections;
- changing the embedding model may require rechunking or at least revalidating
  the existing chunks;
- decoding arbitrary token slices can interact badly with byte/Unicode
  boundaries, so use the tokenizer's supported encode/decode path.

Tokens are integer units produced by a tokenizer; they are not necessarily
whole words. OpenAI's `tiktoken`, for example, uses byte-pair encoding and notes
that common subwords can become tokens. The practical rule is:

> Choose the size measurement from the downstream constraint, then apply
> semantic boundary rules within that budget.

Character sizing is acceptable for the first project exercise. Before selecting
an embedding model, inspect its tokenizer and maximum input length, measure the
actual document distribution, and turn truncation into a test rather than an
assumption.

## Boundary-aware splitting mechanics

A boundary-aware splitter uses a hierarchy of preferred separators. A common
generic order is:

```text
section or heading -> blank line -> newline -> sentence -> space -> hard cut
```

The idea is recursive, not merely “split on paragraphs.” Try the strongest
semantic boundary first. If one unit is still too large, retry that unit with a
weaker boundary. A hard cut is the final progress guarantee for a long URL,
identifier, OCR artefact, or word that exceeds the limit.

Important implementation invariants:

- Validate `chunk_size > 0`.
- Validate `0 <= chunk_overlap < chunk_size`; otherwise the window cannot make
  forward progress.
- Account for separator lengths when merging units.
- Never emit an empty or whitespace-only chunk.
- Ensure every loop advances even for an oversized indivisible unit.
- Define whether whitespace is preserved exactly or normalised. Test according
  to that contract.
- Do not claim sentence-aware splitting if the code only sees blank lines.

The current `split_document` docstring says it splits recursively by blank
lines, lines, and spaces. The implementation actually groups only double-newline
paragraphs. It therefore needs both a code fix and a truthful docstring.

## Oversized paragraphs

Paragraph grouping works until a paragraph itself is larger than the limit.
Financial reports commonly contain long risk paragraphs, HTML-derived text with
missing breaks, or OCR output collapsed into one line.

If an oversized paragraph becomes one chunk:

- the configured limit is false;
- the embedding API may truncate or reject it;
- one vector represents too many topics;
- the passage can consume too much generation context;
- tests using only short prose will miss the defect.

A robust strategy applies progressively weaker separators to only that
oversized unit. If even one word is longer than the limit, the contract must
choose between a hard split, an explicit error, or a documented oversized
chunk. Silent oversizing is the weakest choice because callers believe the
limit was enforced.

## Overlap mechanics

Overlap repeats the tail of one chunk at the start of the next. It protects facts
whose meaning crosses a boundary.

Illustrative source:

```text
Revenue was $85.8 billion. The increase was driven by Services.
Services revenue reached $24.2 billion, up 14 percent year over year.
```

Without overlap, a boundary after the first sentence may separate “the
increase” from its explanation. With overlap, the next chunk could repeat the
last sentence or trailing words from the previous chunk.

Overlap is a target, not always an exact count, when semantic boundaries are
respected. Define it precisely:

- **Sliding-character overlap:** move the next window by
  `chunk_size - chunk_overlap`. Exact but may cut words.
- **Whole-unit overlap:** retain complete trailing sentences, lines, or words
  until the overlap budget is reached. More readable, but the actual overlap
  may vary.
- **Parent context:** retrieve a small child chunk but later expand to its
  containing section/page. This reduces duplicated vectors but adds lookup and
  context-assembly complexity.

More overlap is not automatically better. It increases record count, embedding
work, storage, near-duplicate search results, and generation-context waste. It
can make recall@k look worse when the top k positions are occupied by copies of
the same passage.

## Worked financial example

Assume page 7 contains this section:

```text
Services

Services revenue was $24.2 billion, up 14 percent year over year.
Management attributed the increase to paid subscriptions and advertising.

Operating cash flow was nearly $29 billion for the quarter.
```

A paragraph-aware splitter should keep the heading with nearby content when
possible. With a deliberately small budget, it might produce evidence units
equivalent to:

```text
[chunk 0]
Services

Services revenue was $24.2 billion, up 14 percent year over year.

[chunk 1]
Services revenue was $24.2 billion, up 14 percent year over year.
Management attributed the increase to paid subscriptions and advertising.

[chunk 2]
Operating cash flow was nearly $29 billion for the quarter.
```

This is illustrative rather than a required exact output. It demonstrates the
questions the contract must answer:

- Does a heading travel with its content?
- Is the repeated sentence worth its storage cost?
- Can a query for “why did Services grow?” retrieve both the value and cause?
- Does each returned chunk still cite page 7 and the Services section?
- If two pages contain “Services,” can stable metadata disambiguate them?

## Source metadata and provenance

Metadata is structured data stored beside a chunk. It supports deterministic
filtering and gives the application enough information to construct a useful
citation. The embedding should capture meaning; it should not be expected to
encode tenant scope, page identity, report version, or authorization.

### Provenance is not the same as a citation

- **Provenance** is the internal chain from chunk to parsed page and source
  revision.
- **Citation** is the user-facing locator derived from that chain, such as
  “Apple Q3 2025 results, page 7, Services.”
- **Support** is a separate judgment that the cited span actually entails a
  particular claim.

A valid source URL and page number do not prove that the source supports the
answer.

### Candidate metadata schema

The first production-shaped schema should be small and query-driven. The fields
below are candidates for Sprint A, not current measured evidence:

| Field | Purpose | Design note |
| --- | --- | --- |
| `document_id` | Stable logical document identity | Must not depend on file location alone |
| `source_revision` | Distinguish updated filings/reports | Could be an immutable source version or content hash |
| `chunk_id` | Idempotent record/upsert identity | Prefer a deterministic string, not a run-local integer |
| `chunk_index` | Preserve order and find neighbours | Zero- or one-based must be explicit |
| `source_uri` | Locate the original | May be absent for a local upload |
| `title` | Human-readable citation context | Do not use as the only identity |
| `page_index` | Parser's zero-based page | Useful internally |
| `page_label` | Printed/user-facing page label | Can differ from PDF index |
| `section_path` | Heading hierarchy | Example: `Results > Services` |
| `company` / `ticker` | Filtering and display | Normalise values and types |
| `fiscal_period` | Disambiguate repeated metrics | Treat as structured metadata, not inferred at query time |
| `content_hash` | Detect content changes/deduplicate | Hash normalisation rules must be stable |
| `parser_version` | Reproduce parse behaviour | A parser upgrade can change chunks |
| `chunker_version` | Reproduce splitting behaviour | Include configuration or a config fingerprint |

Store metadata that the application will filter on, cite, update, or audit.
Avoid copying every available source attribute “just in case”; wide inconsistent
metadata becomes hard to migrate and reason about.

### Stable identifiers

A run-local sequence such as `0, 1, 2` is not globally stable. Two documents can
both produce chunk `0`, and inserting an early paragraph can renumber every
later chunk.

A stable design usually derives identity from an immutable source identity plus
a source revision and either a structural locator or content fingerprint. There
is no universal best formula:

- position-based IDs make neighbour lookup easy but churn when earlier content
  moves;
- content-hash IDs survive movement but duplicate identical passages and change
  after small edits;
- hybrid IDs can include document/revision, page/section, ordinal, and a short
  hash, at the cost of longer IDs.

The important operational contract is idempotency: re-ingesting the same source
revision must not create duplicate records. Re-ingesting a changed revision
must not leave stale old chunks searchable.

### Metadata types and vector stores

Vector stores accept a narrower metadata vocabulary than arbitrary Python
dictionaries. Current Chroma documentation supports filtering by metadata and
shows scalar strings, numbers, and booleans, with current support for homogeneous
arrays in relevant APIs. Treat exact syntax and supported types as
version-sensitive. Keep core provenance typed in application models and map it
to the selected store deliberately.

Trusted authorization metadata deserves special handling. A model-produced
`tenant_id` or `is_public` value must never define access. The ingestion service
must attach trusted scope, and query code must apply it before semantic search.

## Financial tables are not ordinary paragraphs

Flattening a table can separate a number from its row label, column header,
currency, scale, or period. This source:

| Segment | Q3 2025 revenue | Q3 2024 revenue |
| --- | ---: | ---: |
| iPhone | $39.3bn | $39.7bn |
| Mac | $7.0bn | $6.5bn |

can become dangerous text such as:

```text
iPhone 39.3 39.7 Mac 7.0 6.5
```

The values remain present but their meaning is fragile. Better options include:

- preserve a small table as Markdown with its title, headers, units, and page;
- for a large table, repeat the headers in every row-group chunk;
- attach table identity and row range metadata;
- keep nearby footnotes with the table or link them as related context;
- retain coordinates or an extraction artefact for visual verification;
- evaluate questions involving row/column, units, periods, totals, and
  footnotes—not only narrative prose.

Tables that cross pages need explicit reconstruction. Page boundaries are useful
for citation, but blindly chunking each page can split a header from later rows.
The parser may also return text in an order different from the visible reading
order. Inspect representative PDFs and compare extracted values against the
rendered original.

## Choosing a strategy

| Strategy | Strength | Weakness | Good starting use |
| --- | --- | --- | --- |
| Fixed characters | Simple and deterministic | Cuts semantics; poor token control | Baseline and unit tests |
| Recursive separators | Preserves natural units where possible | Rules are language/layout dependent | General report prose |
| Token windows | Controls model budget | Tokenizer-specific; may cut structure | Near hard model limits |
| Sentence grouping | Coherent prose | Sentence detection errors; weak for tables | Narrative sections |
| Section-aware | Strong topical coherence | Depends on reliable headings | Well-structured filings/reports |
| Table-aware | Preserves row/column meaning | Parser and schema complexity | Financial statements |
| Semantic chunking | Can detect topic shifts | Extra model/cost/variance and harder reproducibility | Only after a measured baseline |
| Parent-child | Precise retrieval plus broader context | More storage/lookups and assembly logic | Long structured documents |

Start with the simplest strategy that respects the corpus structure. Add
complexity only after a failure set shows what it fixes.

### When chunking may be unnecessary

Do not build a chunk/index pipeline automatically. A full authorised document
may be preferable when it is small, infrequently queried, fits comfortably in
the relevant context budgets, and whole-document processing performs well on
the evaluation set. This is a baseline to test, not an excuse to ignore cost,
latency, or lost-in-the-middle behaviour.

## Failure symptoms and diagnosis

### Symptom: the correct report is found, but the exact figure is absent

Check, in order:

1. Was the page/table parsed correctly?
2. Was the figure dropped or detached during normalisation?
3. Does any indexed chunk contain the complete fact, unit, and period?
4. Was the chunk truncated by the embedding path?
5. Did metadata filters exclude it?
6. Did retrieval rank it below `k`?

Changing the prompt cannot repair missing indexed evidence.

### Symptom: top results are near-duplicates

Likely causes include excessive overlap, duplicate source revisions, or
re-ingestion without idempotent IDs. Inspect chunk IDs, content hashes, source
revisions, neighbour positions, and ingestion logs before changing the
embedding model.

### Symptom: a citation opens the wrong page

Check whether the code confused a zero-based PDF page index with a printed page
label, discarded page boundaries before splitting, or copied the parent
document's first page onto every child chunk.

### Symptom: the answer uses the right number for the wrong period

Repeated financial language can retrieve a semantically similar but wrong
quarter. Ensure the chunk includes the nearby period/unit and store normalised
period metadata. Add a case where the same metric appears in two quarters.

### Symptom: one tenant's source appears in another tenant's results

Treat this as a security incident, not a relevance problem. Verify the trusted
ingestion scope and pre-retrieval metadata filter. A prompt instruction is not
an access-control boundary.

### Symptom: changing `chunk_size` appears to do nothing

The function may ignore an argument, an old index may still be queried, or the
same chunker version may be reused accidentally. Log safe configuration
identifiers, rebuild into an isolated index, and inspect actual chunk-length
distributions.

## Testing and evaluation

### Deterministic unit tests

Test the splitter independently from embeddings:

- empty and whitespace-only input;
- one unit smaller than the limit;
- multiple paragraphs exactly around the boundary;
- one paragraph larger than the limit;
- one word or OCR token larger than the limit;
- zero/negative size and invalid overlap;
- separator length at the boundary;
- overlap at `0`, a typical value, and `chunk_size - 1`;
- no empty chunks, no infinite loop, deterministic output;
- coverage/order under the declared whitespace-normalisation contract;
- metadata propagation and unique deterministic IDs;
- page and section changes;
- repeated ingestion of the same revision.

### Corpus-level diagnostics

Record distributions rather than only averages:

- chunk count per document/page;
- characters and model tokens per chunk (min, median, p95, max);
- actual overlap distribution;
- fraction of chunks created by hard-cut fallback;
- duplicated-content rate;
- missing required metadata rate;
- parser warnings and table extraction failures.

### Retrieval metrics

Build questions whose expected evidence is labelled by stable chunk/source IDs.
Then compare chunking configurations on the same dataset:

- **Recall@k:** for how many questions does at least one relevant chunk appear
  in the top `k`?
- **MRR:** how early does the first relevant chunk appear?
- **Precision@k:** how many of the returned chunks are relevant?
- **citation/source accuracy:** does the returned locator identify the right
  report/page/section?

Also measure latency, index size, embedding volume, and generated-context tokens.
Retrieval success does not prove answer faithfulness; generation and citation
support need separate checks.

## Applying this to the current project

### Verified current state

- `Document` contains a title, content, page number, optional source URL, and a
  generic metadata dictionary.
- `RAGChunk` contains a run-local integer ID, content, and generic metadata.
- `split_document` groups blank-line paragraphs using character length.
- Empty text is handled.
- Existing tests cover empty text, basic paragraph grouping, and prompt
  construction.
- The current implementation ignores `chunk_overlap` and can emit an oversized
  paragraph.

### Planned, not yet implemented or measured

- recursive fallback for oversized units;
- overlap semantics and validation;
- typed document-to-chunk metadata propagation;
- deterministic stable document/chunk IDs;
- page/section/table-aware ingestion;
- tokenizer/model limit checks;
- persistent vector indexing and real retrieval;
- retrieval evaluation comparing configurations.

Do not describe these planned items as project experience until code and tests
provide evidence.

## Interview questions and model answers

### 1. How do you choose chunk size and overlap?

**Concise answer:** I start from document structure and the embedding/context
constraints, then compare a few configurations on a labelled retrieval set.
Larger chunks preserve context but dilute topics and cost more; smaller chunks
improve precision but can split evidence. Overlap protects boundaries but adds
duplicates, storage, and context waste. I choose with recall@k, MRR, citation
quality, latency, and cost rather than a universal number.

**Follow-up:** Why not optimize answer accuracy only?

Because an end-to-end score hides whether failures came from parsing,
retrieval, or generation. I first prove the expected evidence is retrievable,
then evaluate whether the model uses it correctly.

### 2. Why can a long paragraph break a paragraph splitter?

**Concise answer:** Paragraph merging only constrains groups of paragraphs. If
one paragraph already exceeds the limit, emitting it unchanged violates the
contract and may cause truncation or weak embeddings. The splitter needs
progressively weaker boundaries and a defined final fallback.

**Follow-up:** What prevents an infinite loop?

Validate that overlap is smaller than the chunk size and guarantee every
fallback consumes input. Add adversarial tests for an indivisible token longer
than the limit.

### 3. Character chunks or token chunks?

**Concise answer:** Characters are simple, reproducible, and model-independent;
tokens control a particular model's true input budget. I can start with
characters for a baseline, but I measure the token distribution with the chosen
embedding tokenizer before release and revalidate after model changes.

**Follow-up:** Are token chunks automatically semantically coherent?

No. Token counting is a size function, not a boundary strategy. I still prefer
sections, paragraphs, sentences, or table rows within the token budget.

### 4. What metadata belongs on a RAG chunk?

**Concise answer:** Enough trusted data to identify the document/revision,
locate and cite the span, preserve order, apply required filters, reproduce the
parse/chunk configuration, and update idempotently. I avoid unqueried metadata
and keep authorization scope trusted and application-controlled.

**Follow-up:** Why not put all metadata into the chunk text?

Text can help the embedding interpret a passage, but structured metadata enables
exact filters and reliable citations. Sensitive or authorization fields should
not be embedded or left to semantic matching.

### 5. How would you create stable chunk IDs?

**Concise answer:** I combine an immutable document identity and source revision
with a deterministic structural locator or content fingerprint. I test that the
same revision re-ingests idempotently and that changed revisions cannot leave
stale chunks searchable.

**Follow-up:** Why is `document_id + chunk_index` sometimes insufficient?

Inserting content early in a document renumbers later chunks. That may be
acceptable for revision-scoped rebuilds, but it is not content-stable across
edits and must be paired with explicit revision and cleanup semantics.

### 6. How do you chunk financial tables?

**Concise answer:** I preserve title, headers, units, period, and row/column
relationships. Small tables can stay together as Markdown; large tables can be
row-grouped with repeated headers and table/page metadata. I verify extracted
values against rendered PDFs and test cross-page headers and footnotes.

**Follow-up:** Why is raw text presence not enough?

The number can survive while its label, unit, or period is lost. A model can
then produce a fluent but incorrect association.

### 7. Retrieval quality fell after adding overlap. Why?

**Concise answer:** Overlap can flood top-k with near-duplicates, reduce result
diversity, and waste the generator's context budget. I inspect duplicate rates
and ranked source IDs, then compare smaller semantic-unit overlap, deduplication,
or parent-context expansion on the same eval set.

**Follow-up:** Does higher recall always justify more overlap?

No. I consider precision, MRR, citation diversity, latency, storage, and answer
quality. A configuration must improve the use-case target without violating
operational constraints.

### 8. What is the difference between provenance and grounding?

**Concise answer:** Provenance tells me where a chunk came from. Grounding asks
whether an answer claim is supported by the supplied evidence. Correct metadata
can lead to the right page while the claim still misreads that page.

**Follow-up:** What would you test?

I test source/page/section accuracy separately from claim-to-span support,
including wrong-unit, wrong-period, conflicting-source, and absent-fact cases.

## Common misconceptions

- “The embedding model handles chunking.” It encodes the input unit it is given;
  it does not restore structure already destroyed by parsing or splitting.
- “More overlap means more context and therefore better answers.” It can create
  duplicate retrieval and context waste.
- “A maximum of 1,000 characters means the model sees at most 1,000 tokens.”
  Characters and tokens are different units.
- “Metadata improves semantic similarity.” Its primary roles are exact
  filtering, provenance, updates, auditing, and citations, although selected
  non-sensitive labels may also be included in embedded text when evaluated.
- “Page number is enough for a citation.” Page numbering can be ambiguous, and
  a page locator still does not prove claim support.
- “Changing the chunker only changes future records.” Without a versioned
  rebuild/cleanup policy, old and new chunks can coexist.

## Revision summary

- Chunking defines the retriever's evidence granularity.
- Size measurement and boundary selection are separate design choices.
- Recursive splitting means falling back to weaker separators for oversized
  units.
- Overlap protects boundaries but trades storage and result diversity for
  repeated context.
- Source/page/section metadata must originate during parsing and propagate into
  every chunk.
- Stable IDs and revisions make ingestion idempotent and stale-data cleanup
  possible.
- Financial tables require preserving labels, headers, units, periods, and
  visual verification.
- Select chunking with labelled retrieval cases and operational metrics, not a
  copied default.

## Closed-note recall questions

1. Why can a paragraph-based splitter violate its own size limit?
2. What is the difference between a size function and a boundary strategy?
3. What two validations guarantee a sliding window can make forward progress?
4. Give two benefits and two costs of overlap.
5. Why should page metadata be attached before pages are concatenated?
6. How do provenance, citation, and claim support differ?
7. Which metadata fields make re-ingestion reproducible and idempotent?
8. Why can a financial table retain every number but lose its meaning?
9. What would you inspect before blaming the embedding model for a missed fact?
10. Which metrics would you compare across two chunking configurations?

## Why this foundation matters for quantitative research

This is a connection to the revised curriculum, not an extra requirement for
the first exercise. Financial research needs to know both **what a number
means** and **when it could have been known**. A chunk with the right words can
still be unusable if its period, currency/scale, company, or source version is
lost.

Consider a synthetic example: a quarter ends in June, its report appears in
August, and an amendment appears in September. June is the reporting period,
not permission to use the August report in a July decision. The September
amendment must not silently replace the version used in an August experiment.
Stable source versions and timestamp provenance make those mistakes testable.

Later metadata work will distinguish reporting period, filing/publication
evidence, first observation, and ingestion time. Unknown availability remains
unknown; an explicit conservative policy determines historical eligibility.
The [SEC timestamp guidance](https://www.sec.gov/about/webmaster-frequently-asked-questions)
also cautions that filing acceptance does not identify the exact time a filing
first appeared on its website.

Interview follow-up: "Does filtering documents by date eliminate look-ahead
bias?" No. The filter needs the correct availability semantics, and the same
rules must apply to structured features and caches. In addition, an LLM may
have learned later outcomes during training. Those issues are studied in
Sprint Q; a source filter alone cannot resolve all of them.

For now, implement only the existing oversized-paragraph exercise with
`chunk_overlap=0`. Preserving text correctly is the first step toward keeping
financial evidence auditable. Overlap and metadata remain subsequent small
changes that you implement yourself.

## Primary references and targeted reading

These links were checked on 12 September 2026. Library APIs, metadata types, and
model/token limits are version-sensitive; verify them against the versions
pinned when implementation begins.

- [LangChain recursive text splitter](https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter): separator fallback order, `chunk_size`, `chunk_overlap`, and `length_function`. Use it to understand the pattern; the first exercise remains direct Python.
- [OpenAI tiktoken README](https://github.com/openai/tiktoken/blob/main/README.md): tokens, BPE, model-specific encodings, and reversible encode/decode behaviour.
- [Chroma: Look at Your Data](https://docs.trychroma.com/guides/build/look-at-your-data): choosing chunk units, collection design, and metadata's filtering/citation roles.
- [Chroma metadata filtering](https://docs.trychroma.com/docs/querying-collections/metadata-filtering): current `where` syntax, operators, and supported metadata values.
- [Sentence Transformers semantic search](https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html): corpus/query embeddings, asymmetric retrieval, top-k results, and the recall/speed trade-off for approximate search.
- [PyMuPDF text extraction recipes](https://pymupdf.readthedocs.io/en/latest/recipes-text.html): blocks/word coordinates and the fact that PDF extraction order may differ from visible reading order.
