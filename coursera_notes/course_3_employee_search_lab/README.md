# Local Lab: Structured Employee Search with ChromaDB

This is an unsolved, gap-focused version of the downloaded IBM employee-search lab. The earlier grocery lab already gave you practice with embedding configuration, collection creation, aligned ingestion, query batching, nested Chroma results, and ranked display. Repeating those steps verbatim would add little.

This lab keeps the valuable new parts and adds the CRUD operations introduced at the start of Course 3 Module 2.

## Why this lab is worth doing

You will practice:

- turning structured rows into useful semantic-search documents;
- separating embedded text from exact, filterable metadata;
- using `get(where=...)` for exact retrieval;
- combining `$gte`, `$in`, and `$and` filters;
- ranking only the records that pass hard filters;
- updating a document while keeping its embedding aligned;
- previewing destructive matches before deleting stable IDs.

## Corrections to the downloaded solution

- `embedding_function` is a top-level `create_collection` argument, not part of the HNSW configuration dictionary.
- `add` inserts new IDs; `upsert`, not `add`, means insert-or-update.
- `n_results` is a result count, not a relevance threshold. A returned candidate can still be a weak semantic match.
- A combined query first restricts eligibility with metadata and then ranks that pool. It does not prove that every eligible employee has the requested skill.
- Metadata filtering is exact relative to stored metadata, but the stored values can still be incomplete, incorrect, stale, or unauthorized.
- Expected rankings and distances can change with model/library versions, so integration checks validate invariants rather than fixed scores.
- The downloaded lab title mentions full-text search but does not actually demonstrate `where_document`.
- Broad `except Exception` blocks hide programming failures; this lab lets errors surface during practice and testing.

## Work sequence

Complete the TODOs in `employee_search_lab.py` in order:

1. Build one semantic employee document.
2. Build aligned IDs, documents, and metadata.
3. Add the employee records.
4. Construct a combined senior/location filter.
5. Retrieve exact metadata matches with `get`.
6. Run semantic search within an optional filtered pool.
7. Update one existing employee.
8. Preview and safely delete filtered records.

Run the dependency-free checker after each TODO:

```bash
python3 coursera_notes/course_3_employee_search_lab/check_lab.py
```

The checker intentionally stops at the first unfinished TODO.

## Optional real Chroma check

Use the same isolated environment as the earlier Course 3 lab:

```bash
python3.12 -m venv .venv-course3
source .venv-course3/bin/activate
python -m pip install --upgrade pip
python -m pip install -r coursera_notes/course_3_employee_search_lab/requirements.txt
python coursera_notes/course_3_employee_search_lab/check_lab.py --integration
```

The first integration run may download `all-MiniLM-L6-v2`. No API key is required.

## Completion evidence

The lab is complete when:

1. all eight fast checks pass;
2. the real integration check passes;
3. you have answered the review questions;
4. you can explain why filtering defines eligibility while similarity defines ranking.

Start with TODO 1 only. Submit it for review before moving to TODO 2 if you want the same sequential feedback style as the previous lab.
