# Test Case Generator — Project Instructions

## Project Purpose

Multi-agent pipeline that generates exhaustive **API and UI test cases** from API documentation, Figma designs, and Jira user stories. Outputs a professional Excel or Word report with test cases distributed across a QA team.

## How to Use

- `/generate-api-tests` — unified gateway: asks API or UI, then runs the appropriate pipeline
- `/generate-ui-tests` — directly start the UI test pipeline (Figma + Jira MCP)
- `/improve-api-tests` — analyze previous output and fill coverage gaps
- `/clear-api-tests` — delete all test output from the `output/` folder

## MCP Server Setup (for UI mode)

The UI pipeline fetches designs from Figma and stories from Jira via MCP. Configure credentials before running:

```bash
# 1. Set your Figma API key (get from figma.com → Account Settings → Personal tokens)
export FIGMA_API_KEY="your-figma-api-token"

# 2. Set your Jira credentials
export JIRA_URL="https://yourcompany.atlassian.net"
export JIRA_USERNAME="your-email@company.com"
export JIRA_API_TOKEN="your-jira-api-token"   # from id.atlassian.com/manage-profile/security/api-tokens
```

MCP servers are pre-configured in `.claude/settings.json`. Once env vars are set, the UI pipeline will automatically connect to Figma and Jira.

## Architecture

```
.claude/
  commands/
    generate-api-tests.md   ← gateway + API orchestrator (STEP 0 asks API vs UI)
    generate-ui-tests.md    ← UI orchestrator (Figma + Jira → UI test cases)
    improve-api-tests.md    ← coverage improvement mode
    clear-api-tests.md      ← output cleanup command
  skills/
    generate-api-tests.md   ← same as command (skill invocation)
    generate-ui-tests.md    ← same as command (skill invocation)
  agents/test_case_generator/
    api-input-analyzer.md              ← reads API input files → analysis JSON
    api-distributor.md                 ← assigns QA members → distributed JSON
    api-endpoint-test-generator.md     ← Agent A: functional tests for ONE endpoint (parallel)
    api-security-edge-generator.md     ← Agent B: security/edge tests for ONE endpoint (parallel)
    ui-input-analyzer.md               ← reads Figma MCP + Jira MCP → UI analysis JSON
    ui-screen-test-generator.md        ← Agent A: functional tests for ONE screen (parallel)
    ui-accessibility-visual-generator.md ← Agent B: a11y/visual tests for ONE screen (parallel)
    api-excel-reporter.md              ← runs generate_excel.py
    api-word-reporter.md               ← runs generate_word.py
    api-story-analyzer.md              ← legacy (not used)
    api-test-designer.md               ← legacy (not used)
    api-test-distributor.md            ← legacy (not used)

input/                 ← place API docs or UI specs here before running
output/
  session_YYYYMMDD_HHMMSS/        ← API sessions
    session.json
    analysis.json
    test_cases.json
    distributed_tests.json
    checkpoint_batch_N.json
    API_Test_Cases_<session_id>.xlsx
  session_YYYYMMDD_HHMMSS_ui/     ← UI sessions
    session.json
    analysis.json
    test_cases.json
    distributed_tests.json
    checkpoint_batch_N.json
    UI_Test_Cases_<session_id>.xlsx

scripts/
  generate_excel.py    ← creates the .xlsx workbook (openpyxl)
  generate_word.py     ← creates the .docx document (python-docx)
  cleanup_output.py    ← clears output/ (--all) or one session (--session <path>)
  check_session.py     ← Stop hook: shows latest session status
```

## Pipeline Flows

### API Pipeline (4 stages)
```
STEP 0: Gateway — asks API or UI
        STEP 4d: Suite type (Regression/Smoke/Sanity/Custom)
[1/4] api-input-analyzer          ← reads all input files → analysis.json
[2/4] Dual-agent parallel batches of 3 endpoints:
        Agent A: api-endpoint-test-generator  ← functional (EP, BVA, Positive, Negative, BDD…)
        Agent B: api-security-edge-generator  ← security/edge (SQL injection, XSS, State Transition…)
        Smoke/Sanity: Agent A only (no Agent B)
        TC_ID ranges: A = tc_counters[us]+1 (001–099), B = tc_counters[us]+100 (100–120)
        Post-processing: renumber all TC_IDs sequentially per User_Story
        → test_cases.json
[3/4] api-distributor             ← assigns QA members → distributed_tests.json
[4/4] api-excel-reporter / api-word-reporter  ← generates final report
```

### UI Pipeline (4 stages)
```
STEP 0: MCP source config (Figma URL + Jira project key)
        STEP 7b: Suite type (Regression/Smoke/Sanity/Custom)
[1/4] ui-input-analyzer           ← Figma MCP + Jira MCP → analysis.json (screens, stories, flows)
[2/4] Dual-agent parallel batches of 3 screens:
        Agent A: ui-screen-test-generator          ← functional (Positive, Negative, Form Validation…)
        Agent B: ui-accessibility-visual-generator ← a11y/visual (WCAG, keyboard, responsive…)
        Smoke/Sanity: Agent A only (no Agent B)
        TC_ID ranges: A = tc_counters[us]+1 (001–099), B = tc_counters[us]+100 (100–120)
        Post-processing: renumber all TC_IDs sequentially per User_Story
        → test_cases.json
[3/4] api-distributor             ← assigns QA members → distributed_tests.json (reused)
[4/4] api-excel-reporter / api-word-reporter  ← generates final report (reused)
```

## Critical Rules for the Orchestrator

1. **YOU write all files** — never delegate file writing to sub-agents. Call Write directly for session.json, analysis.json, test_cases.json, distributed_tests.json.
2. **Parallel batches of 3** — spawn endpoint/screen agents for 3 items SIMULTANEOUSLY in a single response. Never sequential.
3. **Dual-agent batches for Regression/Custom** — each item gets Agent A (functional) + Agent B (security/a11y) in the same parallel batch (up to 6 agents per batch). Smoke/Sanity use Agent A only (3 agents max).
4. **TC_ID collision prevention** — Agent A: tc_counters[us]+1 (001–099); Agent B: tc_counters[us]+100 (100–120). Renumber sequentially post-batch.
5. **Analyzer agents handle parsing** — `api-input-analyzer` for API, `ui-input-analyzer` for UI. Never parse manually.
6. **api-distributor handles assignment** — reused for both API and UI pipelines.
7. **Agents return text only** — all agents return raw JSON. Parse and write files yourself.
8. **Checkpoint after each batch** — write `checkpoint_batch_N.json` after every parallel batch.
9. **Retry once on invalid JSON** — if any agent returns invalid JSON, retry once with explicit instructions.
10. **Ask before clearing** — never delete output folders without explicit user confirmation.
11. **OpenAPI in HTML** — if `.html` file is in `input/`, OpenAPI spec is inside `<script id="data" type="application/json">`.

## Input File Convention

### API Mode
| File | Purpose |
|------|---------|
| `config.json` | Project name, QA team, base URL, auth type, distribution strategy |
| `user_story.md` or `userstory.md` | User stories with `US_N` identifiers |
| `business_rules.md` | Domain business rules |
| `endpoints.md` | API endpoint specs (if not using OpenAPI) |
| `*.html` | OpenAPI spec embedded in HTML (ReDoc/Swagger export) |

### UI Mode (files fallback when MCP is unavailable)
| File | Purpose |
|------|---------|
| `config.json` | Project name, QA team, app base URL, distribution strategy |
| `user_story.md` or `userstory.md` | User stories with `US_N` identifiers |
| `screens.md` or `ui_specs.md` | Screen definitions with components and routes |
| `figma_export.json` | Figma JSON export |
| `business_rules.md` | Business rules referencing screen names |

## Test Case Structure

Every test case is a 14-element array (same format for API and UI):
```
[TC_ID, User_Story, Title, Endpoint/Screen, Method/Action, Preconditions, Test_Data/Steps,
 Expected_Status/Result, Expected_Behavior, Test_Type, Priority, Assigned_QA, Result, Comments]
```

- **API**: Test_Data includes RestAssured, Postman, TestNG, Cucumber, Java syntaxes
- **UI**: Test_Steps includes Playwright, Cypress, Selenium, Appium syntaxes

## Improvement Mode

When user says "improve": run `/improve-api-tests`. Works for API sessions only.

## Stop Hook

`scripts/check_session.py` runs on every Claude stop event and shows:
- Incomplete sessions (status ≠ "completed")
- The latest generated report path and file size
