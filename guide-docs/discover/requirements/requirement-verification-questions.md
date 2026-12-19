# Requirements Verification Questions - Module 3a

## Question 1: Error Handling for Missing Asker
When the tool is called without an asker_id in the request's _meta (which should never happen in production, but might in tests or during debugging), what should the error message say?

A. Raise ValueError with "No asker_id provided in request metadata"
B. Raise RuntimeError with "Missing asker in request metadata"
C. Return an empty list []
D. Other (please describe)

**Recommended:** A - Clear and specific about what's missing and where.

[Answer]: A


## Question 2: Return Format for Unknown Employee
If the asker_id exists in _meta but that employee has no claims in the CSV (or the employee doesn't exist), what should the tool return?

A. An empty JSON list []
B. Raise an error "Employee not found"
C. Return {"claims": [], "message": "No claims found"}
D. Other (please describe)

**Recommended:** A - The test expects an empty list, which is cleaner than an error for a valid but claim-less employee.

[Answer]: A


## Question 3: CSV Reading Approach
How should the tool read expense_claims.csv?

A. Use Python's csv module with DictReader
B. Use pandas to read and filter the CSV
C. Load it once at server startup and cache it in memory
D. Other (please describe)

**Recommended:** A - Simple, no extra dependency, and the file is small. Caching (C) would be faster but adds complexity for a learning module.

[Answer]: A


## Question 4: Date Sorting
The test expects claims "newest first" by which date field?

A. expense_date (when the expense happened)
B. submitted_on (when the claim was filed)
C. Sort by claim_id descending (assuming higher IDs are newer)
D. Other (please describe)

**Recommended:** B - "submitted_on" is when the claim entered the system, which is what "newest claim" usually means in a finance workflow.

[Answer]: A


## Question 5: Field Names in Response
The test expects fields like "claim_id", "employee_id", "expense_date". Should we return all columns from the CSV exactly as they are, or select/rename any?

A. Return all 9 columns from the CSV as-is (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on)
B. Exclude internal fields like decided_by
C. Rename fields to camelCase for the JSON response
D. Other (please describe)

**Recommended:** A - The test checks for all 8 fields it lists, and the CSV has 9. Return them all to keep it simple and complete.

[Answer]: A


## Question 6: Input Schema Validation
The tool must accept no inputs. How should we enforce that?

A. Create an empty Pydantic model: `class GetMyExpenseClaimsInput(BaseModel): pass`, and use it as the type hint
B. Use `ctx: Context` as the only parameter (no data parameter at all)
C. Both: no data parameter AND document it clearly in the docstring
D. Other (please describe)

**Recommended:** C - Following the `search_handbook` pattern (which has a data parameter), we'd normally have one, but here we explicitly want zero inputs. The test checks the schema has no properties, so we need an empty BaseModel or no input parameter at all. Option C (no parameter + docstring) is cleanest.

[Answer]: C


---

## Assumptions

1. **Data location:** The CSV files are at `data/expense_claims.csv` and `data/employees.csv` relative to the project root.

2. **CSV format:** The expense_claims.csv format shown in the first 6 rows is complete and consistent throughout the file.

3. **Asker ID format:** Employee IDs follow the pattern "E" + digits (e.g., E012, E017, E999).

4. **Security boundary:** The _meta.asker_id is trusted. The desk (mcp_runtime.py) sets it from the authenticated session, so the tool doesn't need to validate that the employee exists in employees.csv—just filter claims by that ID.

5. **Concurrency:** Since each message gets a fresh MCP server connection (per mcp_runtime.py), we don't need thread-safe CSV reading or caching.

6. **File path resolution:** The tool runs in the finnacle_mcp_server module, so file paths are relative to the project root (where pyproject.toml lives).
