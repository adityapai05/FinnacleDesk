# Execution Plan - Module 3a: Expense Claims Tool

## Summary
Add one tool function to the existing MCP server. No new files, no changes to the desk or runtime. The tool reads the CSV, filters by asker, sorts by expense date, and returns JSON.

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool.

**Why here:** This file already imports FastMCP, logging, and Context. It's where all MCP tools live.

**Changes:**
- Import `csv` from the standard library (add to imports at top)
- Import `Path` from pathlib (add to imports at top)
- Define an empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- Define the tool function decorated with `@mcp.tool()`
- Inside the function:
  1. Get asker_id from `ctx.request_context.meta` using `getattr()`
  2. Raise `ValueError` if asker_id is None
  3. Log the call to stderr using `logger.info()`
  4. Open `data/expense_claims.csv` using `Path` and `csv.DictReader`
  5. Filter rows where `employee_id == asker_id`
  6. Sort by `expense_date` descending
  7. Return as JSON string using `json.dumps()`

**Lines added:** Approximately 40 (input model, function signature, docstring, logic, return)

## Files Not Changing

- **`mcp_runtime.py`**: Already passes `asker_id` in `_meta` correctly
- **`handler.py`**: Module 3b will connect the tool to the agent; not needed yet
- **`tests/test_module3a.py`**: Locked test file, don't touch
- **`data/expense_claims.csv`**: Data is given
- **`pyproject.toml`**: All dependencies already pinned

## Tests to Write

No new test file needed. The locked `tests/test_module3a.py` has 7 tests covering:
- Tool exists in MCP server
- Zero-input schema
- Data isolation (E017 sees only their claim)
- Sorting (E012's claims come newest first)
- Field format (8 required fields)
- Error on missing asker
- Empty list for unknown employee

## Tests to Run

After implementing:
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - shows only EXP-0033
3. `uv run tools_check.py --as E012` - shows EXP-0031, EXP-0027 in that order
4. `uv run check.py` - all environment and endpoint checks pass

## What We Will Not Do

- **No caching:** Read the CSV fresh each call. It's simple and the file is small (6 rows in the sample)
- **No pandas:** Use stdlib `csv` module to avoid adding a dependency
- **No employee validation:** If asker_id is "E999" (unknown), return empty list; don't check `employees.csv`
- **No amount parsing:** Return amounts as strings from the CSV; the AI model can interpret "650" or "4200" as rupees
- **No field filtering:** Return all 9 CSV columns, not just the 8 the test checks

## Order of Work

1. **Add imports** (`csv`, `Path`) to `finnacle_mcp_server/server.py`
2. **Define input model** `GetMyExpenseClaimsInput` as empty Pydantic BaseModel
3. **Write function signature** with `@mcp.tool()` decorator and Context parameter only
4. **Write docstring** describing what the tool returns, field formats, and that it takes no input
5. **Implement function body:**
   - Get and validate asker_id
   - Log the call
   - Read and filter CSV
   - Sort by expense_date descending
   - Return JSON
6. **Run tests** and verify output

This is one unit of work: a single tool function in one file.
