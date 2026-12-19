# Module 2: Requirements

## Goal

The FinnacleDesk answers Finance questions from the company handbook instead of from Gemini's memory. The desk searches the handbook, gives relevant passages to Gemini as context, and shows as sources only the rule IDs that the search actually found. A finance team member can check every answer against its sources.

## Functional Requirements

### FR1: Split the handbook into searchable passages
The handbook is split into one passage per rule (12 rules total). Each passage has:
- **rule_id**: The rule identifier (e.g., FIN-001, AUTO-001)
- **title**: The rule's title (e.g., "Meals")
- **text**: The rule's content, from the end of its heading to the start of the next heading, preserving all formatting including blank lines and list markers
- **full_content**: The combined text that gets embedded: `"{rule_id} {title}\n\n{text}"`

The splitting uses the given `RULE_ID_PATTERN` regex and strips extra whitespace from headings. The last rule's text runs to the end of the file.

**Test**: `split_into_rules()` returns 12 rules from the saved handbook, each with all four fields; FIN-001's text contains "2,500" but not "FIN-003".

### FR2: Search the handbook by meaning
Given a question, the search returns the TOP_K (5) closest handbook passages, ordered best match first. Each result has:
- **rule_id, title, text, source**: From the passage's metadata
- **score**: How close the match is, from 0 (unrelated) to 1 (identical meaning)

The score is 1 minus the cosine distance that Chroma returns, clamped to [0, 1]. The search returns all TOP_K passages if they exist, without filtering by score.

**Test**: The fake index test shows FIN-003 first with a score above 0.99; all scores are between 0 and 1, ordered best first; the live test finds FIN-001 in the top 3 for "What is my meal limit?"

### FR3: Show only rule IDs the search found
Given Gemini's reply and the search passages, extract the rule IDs the reply mentions that the search actually found. Rule IDs the search didn't find (like a made-up FIN-099) are never in the result. The result preserves the order the reply first mentions each ID, with duplicates removed.

Rule IDs are uppercase only (FIN-001, not fin-001), matched with word boundaries.

**Test**: A reply mentioning "FIN-099 and FIN-001" with passages [FIN-001, FIN-003] returns only ["FIN-001"]; the handler test shows no citation for FIN-099.

## Guardrails

**G1: No secrets in code or index**  
API keys stay in `.env`. The handbook is public company policy, so embedding it is safe. The key check on staged files must find nothing.

**G2: No rule swallowing**  
Each rule's text stops at the next heading, so FIN-001 doesn't swallow FIN-003's heading or text. This is enforced by finding all headings first, then extracting text between them.

**G3: No made-up sources**  
A rule ID that Gemini invents (such as FIN-099) but the search never found is never shown as a source. The `found_rule_ids()` function filters the reply's IDs against the passages list, so the handler can trust it.

**G4: Stable dependencies**  
`chromadb` stays at 1.5.9 as pinned in `pyproject.toml`. The given helpers (`open_collection`, `embed_question`, the download, the embedding) are not changed.

## How each requirement is tested

| Requirement | Test |
|-------------|------|
| FR1 | `test_the_handbook_splits_into_its_12_rules()` checks count and IDs; `test_each_rule_has_its_id_title_and_text()` checks FIN-001's fields and boundaries |
| FR2 | `test_the_closest_rule_comes_first()` checks FIN-003 is first with score > 0.99; `test_passages_are_best_first_with_all_their_fields()` checks ordering, score range, and fields; `test_live_the_meal_question_finds_fin_001()` checks the real index |
| FR3 | `test_only_rule_ids_the_search_found_are_kept()` checks filtering and order; `test_a_made_up_rule_is_never_shown_as_a_source()` checks the full flow with FIN-099 |
| G1 | The key check command before commit |
| G2 | `test_each_rule_has_its_id_title_and_text()` checks FIN-001's text doesn't contain "FIN-003" |
| G3 | `test_a_made_up_rule_is_never_shown_as_a_source()` checks FIN-099 is never cited |
| G4 | `uv run check.py` checks linting and types; manual check that `chromadb==1.5.9` in `pyproject.toml` |

The success criteria add: `uv run build_index.py` ends with "Rules indexed: 12", and two manual CLI tests with `ask.py` check that FIN-001 is cited for a meal question and FIN-099 is never cited.
