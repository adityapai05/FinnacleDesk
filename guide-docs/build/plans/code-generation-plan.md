# Code Generation Plan - Module 3a: Expense Claims Tool

## Steps

### Step 1: Add imports to server.py
- [x] Add `import csv` after the existing imports
- [x] Add `from pathlib import Path` after the existing imports
- [x] Place these with the other stdlib imports, before the third-party imports

### Step 2: Define the empty input model
- [x] Below the existing `SearchHandbookInput` class, add `GetMyExpenseClaimsInput(BaseModel)` with `pass` as the body
- [x] Add a docstring: "The checked input of get_my_expense_claims. Takes no parameters."

### Step 3: Write the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Note: No data parameter, only `ctx: Context`

### Step 4: Write the docstring for the AI model
- [x] First line: "Get the expense claims of the employee who is asking."
- [x] State: "Takes no input. The employee is identified by the system."
- [x] Describe return: "Returns a JSON list of expense claim objects, newest expense first."
- [x] List each field: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (in rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] Keep it clear and factual for the AI model to understand when to use this tool

### Step 5: Implement getting and validating the asker
- [x] `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] If `asker_id is None`, raise `ValueError("No asker_id provided in request metadata")`
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

### Step 6: Read and filter the CSV
- [x] Define `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file and create a `csv.DictReader`
- [x] Filter rows: keep only where `row["employee_id"] == asker_id`
- [x] Collect filtered rows into a list

### Step 7: Sort by expense_date descending
- [x] Sort the list using `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`
- [x] This sorts newest expense first (2026-12-07 before 2026-11-20)

### Step 8: Return as JSON
- [x] Use `json.dumps(sorted_claims, ensure_ascii=False)` to convert to JSON string
- [x] Return the JSON string
- [x] Note: The function signature returns `str`, which is what MCP tools do

## Verification After Implementation

After completing all steps:
- [x] Run `uv run pytest tests/test_module3a.py` - expect all 7 tests to pass
- [x] Run `uv run tools_check.py --as E017` - expect only EXP-0033
- [x] Run `uv run tools_check.py --as E012` - expect EXP-0031, EXP-0027
- [x] Run `uv run check.py` - expect all PASS

## Implementation Notes

**Why Path(__file__).parent.parent?**  
The tool function is in `finnacle_mcp_server/server.py`. Going up one level (`.parent`) gets to `finnacle_mcp_server/`, going up again gets to the project root where `data/` lives.

**Why no Pydantic validation on the input model?**  
The model is empty (`pass` only), which makes the tool's input schema have no properties. This is intentional: we want zero inputs.

**Why log to stderr?**  
The `logger` object is already configured in the module to write to stderr. MCP uses stdout for the protocol, so any `print()` would break the connection.

**Why sort by expense_date not submitted_on?**  
The student chose option A in the requirements questions, sorting by when the expense happened, not when it was submitted. The test will confirm this is correct.
