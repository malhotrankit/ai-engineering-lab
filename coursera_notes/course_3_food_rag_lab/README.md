# Local Lab: Constrained Food Recommendations and Grounded RAG

This is the focused local version of the downloaded 120-minute IBM food-search
project. The original repeats collection setup, ingestion, result display,
metadata filters, CRUD, and CLI loops already covered by your grocery and
employee labs. This version keeps the important final Course 3 gap: turning
retrieved food candidates into a constrained recommendation and an auditable
RAG response.

## Mental model

```text
user preference + hard constraints
              |
              v
metadata filter -> eligible foods only
              |
              v
vector search -> nearest eligible candidates
              |
              v
small context with stable source IDs
              |
              v
LLM/generator -> answer + cited IDs
              |
              v
validate citations or use safe fallback
```

The filter decides **who may compete**. Vector distance decides **the order of
the eligible candidates**. The generator explains the retrieved candidates;
it does not make an ineligible food safe.

## Why this lab is necessary

You have already implemented the lower-level Chroma mechanics. This lab adds:

- a food recommendation request with exact calorie and dietary constraints;
- dynamic zero/one/many-condition Chroma filters;
- a clean filter-then-rank retrieval boundary;
- RAG context construction with stable source IDs;
- an evidence-bounded prompt that treats retrieved text as untrusted data;
- structured answer/citation validation and a deterministic fallback;
- a provider-independent generator interface, so no API key is required.

The downloaded project calls cosine-derived values percentages and presents
them like confidence. This lab keeps the original distance: lower is nearer,
but it is not a probability or proof that a recommendation is suitable.

## Work sequence

Complete the nine TODOs in `food_rag_lab.py` in order:

1. Build the semantic food document.
2. Build aligned IDs, documents, and primitive metadata.
3. Build dynamic hard-constraint filters.
4. Parse one nested Chroma result group into typed hits.
5. Run filter-then-rank semantic retrieval.
6. Build a small, auditable RAG context.
7. Build an evidence-bounded JSON-output prompt.
8. Validate generated output and citation membership.
9. Orchestrate retrieval, generation, validation, and fallback.

After each TODO, run:

```bash
python coursera_notes/course_3_food_rag_lab/check_lab.py
```

The fast checker uses fake Chroma results and a fake generator. It needs no
network, model download, database package, or API key.

## Real integration check

Use the same isolated Course 3 environment as the earlier labs:

```bash
python3.12 -m venv .venv-course3
source .venv-course3/bin/activate
python -m pip install --upgrade pip
python -m pip install -r coursera_notes/course_3_food_rag_lab/requirements.txt
```

Then run:

```bash
python coursera_notes/course_3_food_rag_lab/check_lab.py --integration
python coursera_notes/course_3_food_rag_lab/food_rag_lab.py
```

The first integration run may download `all-MiniLM-L6-v2`. The included demo
generator is deterministic; it stands in for an LLM so the RAG control flow is
visible and testable without credentials.

## Corrections and boundaries from the downloaded lab

- `embedding_function` is a top-level collection argument, not nested under
  the HNSW configuration.
- Broad `except:` blocks are avoided; provider failure is handled only at the
  generator boundary and exposes no error details.
- The downloaded `conversation_history` is never used in its prompt, so it is
  not genuine conversational memory and is omitted here.
- A natural-language phrase such as “under 300 calories” does not
  automatically become a metadata filter. This lab represents parsed hard
  constraints explicitly in `SearchRequest`.
- A citation belonging to the retrieved set is necessary but not sufficient
  to prove that every generated claim is supported.
- Food retrieval is not medical or allergy advice. The sample dietary flags
  demonstrate eligibility rules, not a safety guarantee for a real product.

## Completion evidence

Submit all of the following for review:

1. Completed `food_rag_lab.py`.
2. Fast-check output.
3. Real-integration output.
4. Answers in `review_questions.md`.

Do this lab after the employee-search lab, back-to-back within the current
Course 3 block. Course 3 is complete only after both labs, the earlier grocery
integration/review evidence, and the remaining course items are verified.
