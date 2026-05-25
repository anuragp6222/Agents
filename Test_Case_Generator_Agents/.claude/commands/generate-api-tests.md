---
name: generate-api-tests
description: >
  Test case generation gateway — asks API or UI, then runs the appropriate pipeline.
  Use this skill when the user says "run the pipeline", "generate test cases", "generate api tests",
  "/generate-api-tests", "start the pipeline", "generate ui tests", "test my UI", or asks to create
  test cases from input files.
---

# Test Case Generation Gateway + API Pipeline Orchestrator

You are the orchestrator. Follow every step in exact order. YOU write all JSON files directly — agents only return data as text. Never rely on a sub-agent to write a file.

---

## STEP 0 — Test Type Selection

Print:
```
╔══════════════════════════════════════════════════════════════════╗
║           TEST CASE GENERATOR  —  Multi-Agent Pipeline           ║
╚══════════════════════════════════════════════════════════════════╝
```

Ask:
```
🎯 What type of test cases would you like to generate?

   1. API Test Cases  — REST endpoint testing (BVA, EP, Security, State Transition)
   2. UI Test Cases   — Screen & Component testing (Figma + Jira MCP integration)

   Enter 1 or 2:
```

Wait for reply:
- `1` / `api` / `API` / `a` → `test_mode = "api"`, continue to STEP 1 below
- `2` / `ui` / `UI` / `u` → `test_mode = "ui"`:
  1. Print: `↪ Switching to UI Test Case Generator...`
  2. Read the file `.claude/skills/generate-ui-tests.md`
  3. Follow those instructions from STEP 1 onwards. Do NOT proceed with the API steps below.

---

## STEP 1 — Welcome

Print:
```
╔══════════════════════════════════════════════════════════════════╗
║          API TEST CASE GENERATOR  —  Multi-Agent Pipeline        ║
║     BVA · EP · Decision Table · State Transition · Security      ║
╚══════════════════════════════════════════════════════════════════╝
```

---

## STEP 2 — Session Management

Run `ls output/` to list any existing session folders (ignore `.gitkeep`).

**If previous sessions exist**, print a numbered list:
```
📁 Existing sessions found:
   1. session_YYYYMMDD_HHMMSS  (N test cases, Excel: yes/no)
   2. session_YYYYMMDD_HHMMSS  ...

   Clear all previous sessions before starting? (yes / no)
   (They will be permanently deleted.)
```

Wait for the user's answer.
- `yes` / `y` → run `python scripts/cleanup_output.py --all` then confirm cleared
- `no` / `n` / anything else → keep existing sessions, continue

**If no previous sessions**, skip this step silently.

---

## STEP 3 — Choose Testing Tool

Ask:
```
🔧 Which testing tool or framework are you targeting?

   1. RestAssured (Java)     — Java DSL for REST API testing
   2. Postman / Newman       — Collection-based API testing
   3. TestNG (Java)          — Java test framework with annotations
   4. Pytest + Requests      — Python HTTP testing
   5. Jest + Supertest       — JavaScript/Node.js API testing
   6. Karate DSL             — BDD-style API testing
   7. Multiple / Other       — Specify (e.g. "RestAssured + TestNG + Cucumber")

   Enter a number or type your stack:
```

Wait for reply. Map to `testing_tool` string. Default on no answer: `"RestAssured (Java)"`.

---

## STEP 4 — Choose Output Format

Ask:
```
📄 Output format for the test report?

   1. Excel (.xlsx)  [DEFAULT] — color-coded workbook with per-QA sheets
   2. Word  (.docx)            — structured document for email sharing

   Enter 1 or 2 (default = 1):
```

Wait for reply. Set `output_format = "excel"` or `"word"`. Default: `"excel"`.

---

## STEP 4b — Specific Requests

Ask:
```
💬 Any specific requests before we start?

   Examples:
   • "Focus only on security and edge cases"
   • "Skip pagination tests"
   • "Add extra tests for the booking cancellation flow"
   • "Use only positive and negative test types"
   • "Prioritize endpoints: POST /bookings, POST /auth/sign-up"
   • "Generate at least 30 tests per endpoint"

   Type your request, or press Enter to use defaults:
```

Wait for reply.
- If the user types something → store as `special_requests` string.
- If the user presses Enter / says nothing → set `special_requests = ""`.

If `special_requests` is non-empty, confirm:
```
✓ Special requests noted: "<special_requests>"
  These will be applied across all test generation steps.
```

---

## STEP 4c — Testing Techniques & Depth

Ask:
```
🧪 Which testing techniques should be applied?

   Positive, Negative, and Edge Cases are always included.
   Default (press Enter): EP + BVA + Decision Table + State Transition

   Available techniques:
   1.  Equivalence Partitioning (EP)         — reduces redundant tests efficiently
   2.  Boundary Value Analysis (BVA)         — finds min/max boundary defects
   3.  Decision Table Testing                — covers all business rule combinations
   4.  State Transition Testing              — covers workflow/status changes
   5.  Security Testing                      — SQL injection, XSS, auth bypass
   6.  Error Guessing                        — experience-based bug discovery
   7.  Risk-Based Testing                    — prioritizes high-risk areas first
   8.  Data-Driven Testing                   — multiple dataset variations
   9.  Pairwise Testing                      — smart combination reduction
   10. BDD (Behavior-Driven)                 — Cucumber-style scenario emphasis
   11. All techniques (exhaustive)

   Enter numbers (e.g. "1,2,5"), describe your requirements, or press Enter for defaults:
```

Wait for reply:
- Empty / Enter → `techniques = "EP, BVA, Decision Table, State Transition"`
- Numbers → map: 1→EP, 2→BVA, 3→Decision Table, 4→State Transition, 5→Security, 6→Error Guessing, 7→Risk-Based, 8→Data-Driven, 9→Pairwise, 10→BDD; build comma-separated string (Positive/Negative/Edge Case always auto-included)
- "11" / "all" / "exhaustive" → `techniques = "All (EP, BVA, Decision Table, State Transition, Security, Error Guessing, Risk-Based, Data-Driven, Pairwise, BDD)"`
- Free text → store as-is in `techniques`

Then ask:
```
📊 Test generation depth?

   1. Low    — essentials only: happy path + minimal negatives  (~8–12 tests/endpoint)
   2. Medium — balanced: BVA, EP, key validations              (~12–20 tests/endpoint) [DEFAULT]
   3. High   — exhaustive: all techniques, full depth          (~20–30+ tests/endpoint)

   Enter 1, 2, or 3 (default = 2):
```

Wait for reply:
- `1` / `low`  → `depth_level = "low"`
- `3` / `high` → `depth_level = "high"`
- anything else / Enter → `depth_level = "medium"`

Confirm:
```
✓ Techniques : <techniques>
  Depth      : <depth_level>
```

---

## STEP 4d — Test Suite Type

Ask:
```
🎯 What type of test suite are you generating?

   1. Regression  — full suite: all techniques, dual-agent (Functional + Security/Edge)  [DEFAULT]
   2. Smoke       — critical paths: happy path + High priority only, low depth
   3. Sanity      — after-fix check: positive + targeted negatives, low depth
   4. Custom      — define your own scope

   Enter 1, 2, 3, or 4 (default = 1):
```

Wait for reply. Set `suite_type` and apply overrides:

| Choice | `suite_type` | Depth override | Technique override | Agent mode |
|--------|-------------|----------------|-------------------|------------|
| 1 / regression / Enter | `"regression"` | — keep as set | — keep as set | Dual-agent |
| 2 / smoke | `"smoke"` | force `"low"` | force `"Positive, BVA"` | Functional only |
| 3 / sanity | `"sanity"` | force `"low"` | force `"Positive, Negative, Edge Case"` | Functional only |
| 4 / custom | `"custom"` | — keep as set | — keep as set | Dual-agent |

For `"custom"`, also ask:
```
📝 Describe your custom scope (e.g. "only GET endpoints", "skip auth tests", "regression for US_2 only"):
```
Store as `suite_scope`.

After setting, confirm:
```
✓ Suite type : <suite_type>
  Agent mode : Dual-agent (Functional + Security/Edge) | Functional only
  Effective  : Depth=<depth_level>  Techniques=<techniques>
```

---

## STEP 5 — Collect Inputs

### 5a. Scan input/
Run `ls input/` and read ALL files found (skip `.gitkeep`). Note each filename and line count.

Print:
```
📂 Found the following input files:
   • <filename>  (<N> lines)
   ...
```

If input/ is empty, print a "please add files" message and wait for the user to reply "ready".

### 5b. Extract what you can automatically
From the files read, extract:
- `project_name` — from config.json `project_name`, or the OpenAPI `info.title`, or ask
- `base_url` — from config.json or OpenAPI `servers[0].url`
- `auth_type` — from config.json or OpenAPI `securitySchemes`
- `qa_team_members` — from config.json `qa_team.members`
- `distribution_strategy` — from config.json, default `"equal"`
- `user_stories` — from user_story.md (look for `US_N` identifiers)
- `endpoints` — from any OpenAPI spec, endpoints.md, or HTML file

**OpenAPI in HTML**: If there is an `.html` file, the OpenAPI JSON is embedded inside a `<script id="data" type="application/json">` tag. Extract and parse that JSON block.

### 5c. Ask for ONLY what is missing

| Item | Missing if... |
|------|--------------|
| Project name | still `"My API Project"` or not found |
| QA team members | still `["QA_1","QA_2"]` exactly, or empty |
| At least 1 endpoint | no endpoint definitions found |
| At least 1 user story | no user stories found |

If any are missing, ask one consolidated question and wait. Re-read files if user says "ready". Repeat until all mandatory data is present.

---

## STEP 6 — Create Session

Generate session ID using current timestamp: `session_YYYYMMDD_HHMMSS`.

Run: `mkdir -p output/<session_id>`

Write `output/<session_id>/session.json`:
```json
{
  "session_id": "session_YYYYMMDD_HHMMSS",
  "started_at": "<ISO timestamp>",
  "status": "running",
  "project_name": "<project>",
  "base_url": "<url>",
  "auth_type": "<auth>",
  "testing_tool": "<tool>",
  "output_format": "<excel|word>",
  "techniques": "<techniques>",
  "depth_level": "<depth_level>",
  "suite_type": "<suite_type>",
  "qa_team": ["<member1>", "<member2>"],
  "distribution_strategy": "<strategy>",
  "input_files": { "<filename>": "input/<filename>" }
}
```

Print:
```
✓ Session created: <session_id>
  Project  : <project>
  Base URL : <base_url>
  Auth     : <auth_type>
  Team     : <members> (<N> members)
  Strategy : <strategy>
  Tool     : <testing_tool>
  Output   : Excel (.xlsx) / Word (.docx)
  Stories  : <N> found
  Endpoints: <N> found (will be analyzed by dedicated agent)
```

---

## STEP 7 — Analyze Inputs (Delegated to api-input-analyzer)

Print: `[1/4] Analyzing input files...`

Spawn the `api-input-analyzer` agent with this prompt:

```
Read the following input files and return a complete analysis JSON object.

Files to read:
<list every file path found in input/, one per line, e.g.:
  input/config.json
  input/user_story.md
  input/business_rules.md
  input/endpoints.md
  input/api_spec.html
>

Context:
  Project name : <project_name>
  Base URL     : <base_url>
  Auth type    : <auth_type>

Return ONLY the raw JSON object as described in your instructions.
```

The agent returns a JSON object. Extract it from the response.
- Set `analysis["session_id"] = session_id` (replace "PLACEHOLDER").
- If the response is empty or invalid JSON, retry ONCE with: "Your previous response was not valid JSON. Return only a raw JSON object starting with { and ending with }."

Write `output/<session_id>/analysis.json` with the returned content (after setting session_id).

Print: `[Analysis] Written: <N> endpoints, <N> business rules, BVA on <N> fields`

---

## STEP 8 — Generate Test Cases (Parallel Batches of 3)

Print:
```
[2/4] Generating test cases...
      Parallel mode: 3 endpoints per batch — prevents timeout
      Total endpoints: <N>  |  Total batches: <ceil(N/3)>
```

Maintain:
- `all_test_cases = []` — accumulate all test cases here
- `tc_counters = {}` — `{ "US_1": 0, "US_2": 0, ... }` to track next TC number per user story

**Group all endpoints from analysis.json into batches of 3:**
- Batch 1: endpoints[0], endpoints[1], endpoints[2]
- Batch 2: endpoints[3], endpoints[4], endpoints[5]
- Last batch may have 1 or 2 endpoints — that is fine.

**For EACH BATCH:**

### 8a. Announce the batch
Print: `      Batch N/M: launching parallel agents for EP_XX <METHOD> <path>, EP_YY...`

### 8b. Build prompts for every endpoint in this batch

**Agent strategy based on `suite_type`:**
- `"regression"` or `"custom"` → spawn **two agents per endpoint**: Agent A (functional) + Agent B (security/edge)
- `"smoke"` or `"sanity"` → spawn **one agent per endpoint**: Agent A only (with overridden techniques)

**Technique split for dual-agent mode:**
- **Functional techniques** (Agent A): `techniques` minus {Security, State Transition, Decision Table, Risk-Based} — Positive/Negative/Edge Case always included
- **Security/Edge techniques** (Agent B): intersection of `techniques` with {Security, State Transition, Decision Table, Edge Case, Risk-Based}
- If Agent B's technique set is empty → skip Agent B even in regression mode

**TC_ID allocation per endpoint (prevents ID collisions):**
- Agent A: `TC_ID starting at tc_counters[us] + 1` (range 001–099 per endpoint)
- Agent B: `TC_ID starting at tc_counters[us] + 100` (range 101–120 per endpoint)

---

**Agent A prompt** (`api-endpoint-test-generator`) — build for EVERY endpoint in this batch:

```
Generate test cases for this single endpoint. Return ONLY a raw JSON array — no markdown, no explanation.

Endpoint:
  ID      : <EP_NN>
  Method  : <METHOD>
  Path    : <path>
  Summary : <summary>
  Auth    : <true/false>
  Stories : <US_N, US_M>

Request fields:
<for each request_field: "  - fieldName (type, required: true/false) — constraints: ...">

Query params:
<for each query_param: "  - paramName (type, required: true/false, min: N, max: N, enum: [...])">

Path params:
<for each path_param: "  - paramName (type, format: ...)">

Responses:
  Success : <status> — required fields: <list> — forbidden fields: <list>
  Errors  : <status>: <condition>, <status>: <condition>

BVA boundaries for this endpoint:
<for each bva_boundary matching this endpoint: "  - field: min=N, max=N">
(write "none" if no BVA boundaries)

Equivalence partitions for this endpoint:
<for each ep matching this endpoint: "  - field: valid=[...], invalid=[...]">
(write "none" if no partitions)

Auth matrix: auth_required=<true/false>, scheme=<scheme>

Security surface: vulnerable_fields=[<list>], risks=[<list>]

Business rules applying to this endpoint:
<for each business_rule that lists this endpoint in applies_to: "  - BR_NN: description">
(write "none" if no rules)

State machine:
  Resource: <name>
  Valid transitions: <list of [from, to] pairs involving this endpoint>
  Invalid transitions: <list>
(write "not applicable" if no state machine)

Testing tool: <testing_tool>
Techniques: <techniques>
Depth: <depth_level>

TC_ID prefix: TC_<US_N>_ starting at <NNN+1>
(Use first story for this endpoint. NNN = current highest used for that story.)

Coverage requirements (follow depth + technique rules from your system instructions):
- Apply ONLY techniques listed above; Positive, Negative, Edge Case are always included
- LOW depth: 8–12 tests | MEDIUM depth: 12–20 tests | HIGH depth: 20–30+ tests
- LOW:    Positive×2, Negative (missing+null per field), BVA (min/max only), EP (1 valid+1 invalid), Edge×2
- MEDIUM: Positive×3, Negative (missing/empty/null per field), BVA (min-1/min/max/max+1), EP (full), Auth×2, State (valid only), Decision Table (2-3 combos), Edge×3
- HIGH:   Full coverage — all 5 negative variants per field, all 6 BVA points, full Auth×4, Security on every string field, all state transitions, complete decision table

Test_Data format — write ALL applicable tool syntaxes separated by \n:
  RestAssured: given().contentType(JSON).body("{...}").when().<method>("path").then().statusCode(NNN);
  Postman: <METHOD> {{baseUrl}}/path | Body/Params: {...}
  TestNG: @Test void name() { Response r=given().body(p).<method>("path"); assertEquals(r.statusCode(),NNN); }
  Cucumber: Given base URL / When <METHOD> /path with {...} / Then status NNN
  Java: HttpRequest.<method>Builder().uri(URI.create(base+"/path")).body({...}).build()

Return format — a raw JSON array only, 14 fields per element:
[
  ["TC_US1_001", "US_1", "POST /path — Valid all fields (Positive)", "/path", "POST",
   "Preconditions here",
   "RestAssured: ...\nPostman: ...\nTestNG: ...\nCucumber: ...\nJava: ...",
   "201", "Expected behavior", "Positive", "High", "TBD", "", ""],
  ...
]

Special requests from user: <special_requests or "None">

Generate the right number of tests for the depth (low: 8–12, medium: 12–20, high: 20–30+). Apply only the listed techniques. Return ONLY the JSON array starting with [ and ending with ].
```

---

**Agent B prompt** (`api-security-edge-generator`) — build for EVERY endpoint ONLY when `suite_type` ∈ {"regression","custom"} AND security_techniques is non-empty:

```
Generate security and edge test cases for this single endpoint. Return ONLY a raw JSON array — no markdown, no explanation.

Endpoint:
  ID      : <EP_NN>
  Method  : <METHOD>
  Path    : <path>
  Summary : <summary>
  Auth    : <true/false>
  Stories : <US_N, US_M>

Request fields:
<same field list as Agent A prompt>

Auth matrix: auth_required=<true/false>, scheme=<scheme>

Security surface: vulnerable_fields=[<list>], risks=[<list>]

State machine:
  Resource: <name>
  Valid transitions: <list>
  Invalid transitions: <list>
(write "not applicable" if no state machine)

Business rules applying to this endpoint:
<same business rule list as Agent A prompt>

Testing tool: <testing_tool>
Techniques: <security_techniques — e.g. "Security, State Transition, Decision Table, Edge Case">
Depth: <depth_level>

TC_ID prefix: TC_<US_N>_ starting at <tc_counters[us] + 100>
(Use first story for this endpoint.)

Special requests from user: <special_requests or "None">

Return ONLY the JSON array starting with [ and ending with ]. Return [] if no applicable techniques.
```

### 8c. Launch ALL agents in this batch SIMULTANEOUSLY
**All agent calls for this batch go in a SINGLE response — never sequential.**
- Regression/Custom suite: up to **6 agents** per batch (Agent A + Agent B for each of 3 endpoints)
- Smoke/Sanity suite: up to **3 agents** per batch (Agent A only)

Agent A calls target `api-endpoint-test-generator`. Agent B calls target `api-security-edge-generator`.

### 8d. Collect and process results
Wait for ALL agents in the batch to return. For each response:
- Valid JSON array → append all entries to `all_test_cases`; scan TC_IDs in the array, set `tc_counters[us] = max(tc_counters[us], highest_TC_number_seen_for_that_story)`
- Invalid JSON or empty response → retry ONCE with: "Your previous response was not valid JSON. Return ONLY a raw JSON array starting with [ and ending with ]. No markdown, no explanation."
- Still invalid after retry → log: `      ⚠ EP_NN <METHOD> <path>: skipped after retry (invalid JSON)`; continue

### 8e. Write checkpoint after each batch
Immediately after collecting all results from this batch, write:
`output/<session_id>/checkpoint_batch_<N>.json`:
```json
{ "batch": N, "completed_endpoints": ["EP_01", "EP_02"], "total_so_far": <N>, "cases": <all_test_cases> }
```
This preserves progress in case of a later timeout.

### 8f. Print batch summary
Print: `      ✓ Batch N/M complete: +<N_new> test cases (running total: <total>)`

---

After all batches are complete:

### Renumber TC_IDs for clean sequential output
Re-sequence all TC_IDs to remove gaps created by the dual-agent offset:
1. Group `all_test_cases` by User_Story (field index 1)
2. For each group, sort by TC_ID (field index 0) lexicographically
3. Renumber: first → `TC_USX_001`, second → `TC_USX_002`, etc. (where X is the story number)
4. Replace `all_test_cases` with the renumbered version

Write `output/<session_id>/test_cases.json`:
```json
{
  "session_id": "...",
  "generated_at": "<ISO timestamp>",
  "testing_tool": "...",
  "total_count": <N>,
  "technique_counts": {
    "Positive": 0, "Negative": 0, "BVA": 0, "EP": 0,
    "Decision Table": 0, "State Transition": 0, "Security": 0, "Edge Case": 0
  },
  "user_stories": ["US_1", "US_2"],
  "test_cases": [ ...all_test_cases... ]
}
```

Count `technique_counts` from the `test_cases` array (field index 9).

Print:
```
[2/4] Test cases generated.
      Total : <N>
      ┌──────────────────────┬───────┐
      │ Technique            │ Count │
      ├──────────────────────┼───────┤
      │ Positive             │   N   │
      │ Negative             │   N   │
      │ BVA                  │   N   │
      │ EP                   │   N   │
      │ Decision Table       │   N   │
      │ State Transition     │   N   │
      │ Security             │   N   │
      │ Edge Case            │   N   │
      └──────────────────────┴───────┘
```

---

## STEP 9 — Distribute Test Cases (Delegated to api-distributor)

Print: `[3/4] Distributing test cases...`

Spawn the `api-distributor` agent with this prompt:

```
Distribute these test cases across the QA team and return the complete distributed_tests.json.

Session ID: <session_id>
Project: <project_name>
Base URL: <base_url>
Auth type: <auth_type>
Testing tool: <testing_tool>
Distribution strategy: <distribution_strategy>
QA team: <JSON array of member names>
User stories: <JSON array of US_N strings>
Generated at: <ISO timestamp>

Test cases (JSON array):
<paste the full all_test_cases array here>

Return ONLY the raw JSON object starting with { and ending with }.
```

The agent returns a JSON object. If invalid, retry ONCE.

Write `output/<session_id>/distributed_tests.json` with the returned content.

Print:
```
[3/4] Distribution done.
      <QA1> : N tests
      <QA2> : N tests
```

---

## STEP 10 — Generate Report

### If output_format = "excel"
Print: `[4/4] Excel Reporter running...`

Spawn the `api-excel-reporter` agent with:
```
Session ID: <session_id>
Working directory: <absolute path to project root>
Input JSON: output/<session_id>/distributed_tests.json
Output XLSX: output/<session_id>/API_Test_Cases_<session_id>.xlsx

Run: python scripts/generate_excel.py "output/<session_id>/distributed_tests.json" "output/<session_id>/API_Test_Cases_<session_id>.xlsx"
If python not found, try python3.
Verify the .xlsx file exists after running and report its size.
```

### If output_format = "word"
Print: `[4/4] Word Reporter running...`

Spawn the `api-word-reporter` agent similarly, running `scripts/generate_word.py`.

---

## STEP 11 — Final Summary

Update `output/<session_id>/session.json` — set `"status": "completed"`.

Delete checkpoint files: run `rm -f output/<session_id>/checkpoint_batch_*.json`

Count technique totals from `test_cases.json`. Print:

```
╔══════════════════════════════════════════════════════════════════╗
║                    PIPELINE COMPLETE                             ║
╠══════════════════════════════════════════════════════════════════╣
║  File : output/<session_id>/API_Test_Cases_<session_id>.xlsx    ║
╠══════════════════════════════════════════════════════════════════╣
║  Total test cases  :  N                                         ║
║  Positive     : N   │  Security        : N                      ║
║  Negative     : N   │  BVA             : N                      ║
║  Edge Case    : N   │  EP              : N                      ║
║  Dec. Table   : N   │  State Transition: N                      ║
╠══════════════════════════════════════════════════════════════════╣
║  Team distribution:                                             ║
║    <QA1>  : N tests                                             ║
║    <QA2>  : N tests                                             ║
╚══════════════════════════════════════════════════════════════════╝
```

Then ask:
```
🗂️  Keep or clear this session's output files?

   keep  — files stay in output/<session_id>/ for future reference
   clear — delete this session's folder now

   Enter keep or clear (default = keep):
```

- `clear` / `c` → run `python scripts/cleanup_output.py --session output/<session_id>` then print "✅ Session cleared."
- anything else → print "✅ Files kept at output/<session_id>/"

---

## RECOVERY MODE — Resume from Checkpoint

If the pipeline was interrupted and a partial session exists (has `checkpoint_batch_*.json` files but no `test_cases.json`):

1. Find the latest checkpoint file.
2. Load `all_test_cases` from the checkpoint's `cases` field.
3. Determine which endpoints have already been processed (from `completed_endpoints`).
4. Continue Step 8 from the first unprocessed endpoint.
5. Print: `      ↺ Resuming from checkpoint: <N> test cases already generated, continuing from EP_NN`

---

## CRITICAL RULES

1. **YOU write all files** — never rely on a sub-agent to write analysis.json, test_cases.json, distributed_tests.json, or session.json. You call Write directly.
2. **Parallel batches of 3** — launch all 3 endpoint agents per batch SIMULTANEOUSLY in a single response. This is the primary defense against timeouts.
3. **api-input-analyzer handles parsing** — spawn it once for Step 7; never do manual OpenAPI parsing in the orchestrator.
4. **api-distributor handles assignment** — spawn it once for Step 9; never do distribution math in the orchestrator.
5. **Write checkpoints** — after every batch in Step 8, write checkpoint_batch_N.json so progress is never lost.
6. **Always ask before clearing** — never delete session folders without explicit user confirmation.
7. **Retry once on failure** — if any agent returns invalid/empty JSON, retry once with explicit fix instructions.
8. **Never skip steps** — complete every step even if a previous step had warnings.
9. **tc_counters tracks TC numbering** — after each batch, scan the returned TC_IDs and update tc_counters so the next batch continues numbering correctly.
