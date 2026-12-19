# Module 2: Requirements verification questions

Before I write the requirements, please answer these questions. Each has options A to D, plus "Other" if none fit. I've marked my recommended option and explained why in one sentence below each question.

After answering, I'll check that your answers fit together as one design.

---

## Question 1: What happens when a rule heading contains extra whitespace or formatting?

A) Reject the entire handbook if any heading doesn't match the pattern exactly  
B) Skip that rule and log a warning, continuing with the remaining rules  
C) Clean the heading by stripping extra whitespace, then try to match the pattern  
D) Include the malformed heading as plain text in the previous rule's text

**Recommended: C** – The cleaned markdown already removes bold markers; stripping extra whitespace handles any export artifacts without losing rules.

[Answer]: C

---

## Question 2: When a rule's text contains blank lines or list formatting, should they be preserved?

A) Remove all blank lines and flatten lists into continuous text  
B) Keep all original formatting including blank lines and list markers  
C) Keep blank lines but remove Markdown list markers  
D) Normalize to single blank lines between paragraphs, keep list markers

**Recommended: B** – The handbook's lists (like the grade limits in FIN-001) are clearer with their original formatting, and Gemini handles Markdown well.

[Answer]: B

---

## Question 3: If the last rule in the handbook has no following heading, where does its text end?

A) At the next markdown section marker (##) even if lower level  
B) At the end of the file  
C) After a fixed number of lines (e.g., 50)  
D) At the first blank line after the heading

**Recommended: B** – The rule runs to the end of the file; there's no next heading to stop it.

[Answer]: B

---

## Question 4: Should `search()` return fewer than TOP_K passages if some have very low scores?

A) Yes, filter out passages with scores below 0.3  
B) Yes, filter out passages with scores below 0.5  
C) No, always return exactly TOP_K passages if they exist  
D) Yes, but only if the best score is above 0.8

**Recommended: C** – The handler decides what to do with low scores; the search just returns the TOP_K closest matches.

[Answer]: C

---

## Question 5: When extracting rule IDs from the reply, should we match case-insensitively?

A) Yes, match "fin-001" and "FIN-001" as the same rule  
B) No, only exact case matches (FIN-001) count  
C) Match case-insensitively but normalize to uppercase in the result  
D) Match case-insensitively during search, but only uppercase IDs are returned

**Recommended: B** – The handbook uses uppercase consistently (FIN-001, AUTO-001), and Gemini has been instructed to cite rule IDs in that format.

[Answer]: B

---

## Question 6: If the reply mentions the same rule ID multiple times, should it appear multiple times in the result?

A) Yes, once for each mention  
B) No, deduplicate but keep the first mention's position  
C) No, deduplicate and sort alphabetically  
D) No, deduplicate and sort by the passage's score

**Recommended: B** – The docstring says "in the order the reply first names them", so each ID appears once at its first position.

[Answer]: B

---

## Assumptions

Based on the code and tests I've read, I'm assuming:

1. **The handbook format is stable**: Every rule starts with `### **RULE-ID Title**` and the cleaned markdown removes the bold markers, leaving `### RULE-ID Title`.

2. **Chroma's cosine distance is between 0 and 2**: It's 1 minus the cosine similarity, which ranges from -1 to 1, giving a distance from 0 (identical) to 2 (opposite). The score clamps to [0, 1] so negative similarities become 0.

3. **Rule IDs in the reply can appear in any context**: They might be in parentheses "(FIN-001)", at the start "FIN-001:", mid-sentence "per FIN-001", or multiple in one sentence "FIN-001 and FIN-003". The regex `\b[A-Z]+-\d{3}\b` with word boundaries catches these.

4. **The TOP_K constant is 5**: That's what I read in `handbook_search.py`, so a search returns at most 5 passages.

5. **The passages list from search is used directly by the handler**: It builds the prompt and calls `found_rule_ids(reply, passages)`, so each passage dict needs `rule_id`, `title`, `text`, `source`, and `score`.

If any of these assumptions are wrong, please tell me now.

