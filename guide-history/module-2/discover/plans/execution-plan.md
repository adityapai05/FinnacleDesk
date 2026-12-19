# Module 2: Execution Plan

## Files to change

### 1. `build_index.py` – Fill `split_into_rules()`
Add the logic to parse the cleaned handbook text and split it into rule passages. This function runs once when building the index.

**What it does:**
- Find all rule headings using `RULE_ID_PATTERN.finditer()`
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, extract text from the end of its heading to the start of the next heading (or end of file for the last rule)
- Strip leading/trailing whitespace from the text, but preserve internal formatting
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with rule_id, title, text, full_content

**Lines changed:** ~15 lines replacing `raise NotImplementedError`

---

### 2. `handbook_search.py` – Fill `search()`
Add the logic to embed the question and query the Chroma collection for the closest passages. This function runs for every user question.

**What it does:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract the results: ids, distances, metadatas from the query response
- Build a passage dict for each result with rule_id, title, text, source (from metadata) and score
- Calculate score as `max(0.0, min(1.0, 1.0 - distance))` to clamp to [0, 1]
- Return the list of passages (already ordered best first by Chroma)

**Lines changed:** ~12 lines replacing `raise NotImplementedError`

---

### 3. `handbook_search.py` – Fill `found_rule_ids()`
Add the logic to extract rule IDs from the reply that the search actually found. This function runs after Gemini replies.

**What it does:**
- Build a set of valid rule IDs from the passages list
- Find all rule IDs in the reply using `RULE_ID.findall(reply)` (the regex with word boundaries)
- Iterate through the found IDs in order, keeping only those in the valid set
- Deduplicate by tracking which IDs we've already added
- Return the list of rule IDs in the order they first appear in the reply

**Lines changed:** ~8 lines replacing `raise NotImplementedError`

---

## Tests to run

1. **Unit tests**: `uv run pytest tests/test_module2.py` – All tests pass (the live test is skipped unless `RUN_LIVE=1`)
2. **Build index**: `uv run build_index.py` – Ends with "Rules indexed: 12"
3. **CLI test 1**: `uv run ask.py "What is my meal limit?" --as E012` – Cites FIN-001
4. **CLI test 2**: `uv run ask.py "What does rule FIN-099 say?" --as E012` – Shows no citation for FIN-099
5. **Linting and types**: `uv run check.py` – All checks pass

---

## What I will NOT do

- Change the given helpers: `open_collection()`, `embed_question()`, the download logic, the embedding logic in `build_index.py`
- Change `handler.py`, `main.py`, `ui/`, or the locked test file `tests/test_module2.py`
- Change the `chromadb` version (stays at 1.5.9)
- Add error handling beyond what the existing code has (the given helpers already handle missing index, missing key)
- Add logging beyond what the existing code has
- Build the web UI for Module 2 (that comes in Module 3)

This is one unit of work: fill three functions to enable RAG search over the handbook.
