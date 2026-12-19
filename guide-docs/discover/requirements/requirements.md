# Requirements - Module 3a: Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` to FinnacleDesk that returns an employee's own expense claims. The tool enforces data isolation: each employee sees only their own claims, with no way for the AI model to request another employee's data.

## Functional Requirements

### FR1: Tool Declaration
The tool is declared in `finnacle_mcp_server/server.py` using the `@mcp.tool()` decorator, following the pattern of the existing `search_handbook` tool.

**Test:** `test_the_tool_exists()` confirms the MCP server lists the tool.

### FR2: Zero-Input Interface
The tool accepts no input parameters. The function signature has only `ctx: Context`, with no data parameter.

**Why:** The AI model writes a tool's arguments. By giving it no parameters, we prevent it from specifying an employee_id, even if prompted maliciously.

**Test:** `test_the_tool_takes_no_inputs()` checks that the tool's input schema has no `properties`.

### FR3: Asker Identification
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is missing, the tool raises `ValueError` with the message "No asker_id provided in request metadata".

**Why:** The desk (via `mcp_runtime.py`) puts the authenticated employee's ID in `_meta`. The tool trusts this value and uses it to filter claims.

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool without `_meta` and expects `result.isError` with "asker" in the error message.

### FR4: Data Filtering
The tool reads `data/expense_claims.csv` using Python's `csv.DictReader`, filters rows where `employee_id` matches the asker, and returns them as a JSON list of objects. If the asker has no claims (or the employee doesn't exist), the tool returns an empty list `[]`.

**Test:** `test_an_employee_sees_only_their_own_claims()` confirms E017 sees only EXP-0033. `test_an_unknown_employee_gets_no_claims()` confirms E999 gets `[]`.

### FR5: Sorting
Claims are sorted by `expense_date` descending (newest expense first).

**Test:** `test_claims_come_newest_first()` checks that E012's two claims come in the order EXP-0031, EXP-0027 (expense dates 2026-12-02, 2026-11-20).

### FR6: Response Format
Each claim is a JSON object with all 9 CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates remain in YYYY-MM-DD format; amounts are strings as they appear in the CSV.

**Test:** `test_each_claim_has_the_described_fields()` checks for 8 fields (the test doesn't check `decided_by`, but we return it anyway).

### FR7: AI Model Description
The tool's docstring describes for the AI model: what it returns (a JSON list of the employee's expense claims), that it takes no input, and each field's meaning and format (dates as YYYY-MM-DD, amounts in rupees).

**Test:** Manual review. The model will read this description when it decides whether to call the tool (in Module 3b).

## Guardrails

### G1: No Cross-Employee Data Leakage
The tool has no input parameter for `employee_id`. The asker's identity comes only from `ctx.request_context.meta.asker_id`, which the desk sets from the authenticated session. The AI model cannot influence this value.

**Enforcement:** The tool's input schema is empty (FR2). The filter in FR4 uses only the `asker_id` from `_meta`.

**Test:** `test_an_employee_sees_only_their_own_claims()` and `test_claims_come_newest_first()` both confirm that the returned claims match only the asker's `employee_id`.

### G2: No Output to stdout
The tool logs to standard error only (using `logger.info()` or `logger.error()`). The MCP server communicates over stdout, so a single `print()` would break the connection.

**Enforcement:** Use `logging` module configured to stderr, never `print()`.

**Test:** Integration test—if the tool printed to stdout, `tools_check.py` and `test_module3a.py` would fail with connection errors.

### G3: Fail Closed on Missing Asker
If `asker_id` is not in `_meta`, the tool raises an error immediately rather than returning all claims or an empty list.

**Enforcement:** Check `asker_id` at the start of the function (FR3).

**Test:** `test_a_call_with_no_asker_is_refused()` confirms the tool returns an error, not data.

## How Each Requirement Will Be Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Tool exists | `test_the_tool_exists()` | Tool name appears in MCP server's tool list |
| FR2: Zero inputs | `test_the_tool_takes_no_inputs()` | Input schema has no properties |
| FR3: Asker check | `test_a_call_with_no_asker_is_refused()` | Error with "asker" in message |
| FR4: Data filtering | `test_an_employee_sees_only_their_own_claims()` | E017 sees only EXP-0033 |
| FR4: Empty result | `test_an_unknown_employee_gets_no_claims()` | E999 gets `[]` |
| FR5: Sorting | `test_claims_come_newest_first()` | E012's claims: EXP-0031, then EXP-0027 |
| FR6: Fields | `test_each_claim_has_the_described_fields()` | Claim has all 8 checked fields, expense_date is "2026-12-07" |
| G1: Isolation | All employee tests | Each sees only their own employee_id |
| G2: No stdout | `tools_check.py --as E017` | JSON output, no connection error |
| G3: Fail closed | `test_a_call_with_no_asker_is_refused()` | Error, not data |

## Success Criteria
1. `uv run pytest tests/test_module3a.py` passes all tests.
2. `uv run tools_check.py --as E017` lists EXP-0033 and no other employee's claims.
3. `uv run tools_check.py --as E012` lists only E012's claims.
4. `uv run check.py` passes every line.
