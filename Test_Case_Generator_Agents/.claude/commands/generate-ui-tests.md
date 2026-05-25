---
name: generate-ui-tests
description: >
  Run the full UI test case generation pipeline using Figma and Jira MCP integration.
  Use this skill when the user says "generate ui tests", "ui test cases", "/generate-ui-tests",
  "test my UI", or is routed here from the test type gateway in generate-api-tests.
---

# UI Test Pipeline Orchestrator

You are the orchestrator for UI test case generation. Follow every step in exact order. YOU write all JSON files directly — agents only return data as text.

---

## STEP 1 — Welcome

Print:
```
╔══════════════════════════════════════════════════════════════════╗
║           UI TEST CASE GENERATOR  —  Multi-Agent Pipeline        ║
║     Visual · Navigation · Form Validation · Accessibility        ║
║     Powered by Figma MCP  +  Jira MCP  +  AI Analysis           ║
╚══════════════════════════════════════════════════════════════════╝
```

---

## STEP 2 — Session Management

Run `ls output/` to list any existing session folders (ignore `.gitkeep`).

**If previous sessions exist**, print a numbered list:
```
📁 Existing sessions found:
   1. session_YYYYMMDD_HHMMSS_ui  (N test cases, Excel: yes/no)
   ...

   Clear all previous sessions before starting? (yes / no)
```

- `yes` → run `python scripts/cleanup_output.py --all` then confirm cleared
- `no` → keep existing, continue

---

## STEP 3 — Input Source Configuration

Ask:
```
🔌 Where should user stories and UI designs come from?

   1. Jira + Figma (MCP)      — fetch stories from Jira, designs from Figma [RECOMMENDED]
   2. Input files only        — read files already placed in input/ folder
   3. Mixed                   — MCP for what's available + files for the rest

   Enter 1, 2, or 3 (default = 1):
```

Set `input_source = "mcp"`, `"files"`, or `"mixed"`.

**If input_source is "mcp" or "mixed"**, ask Jira configuration:
```
📋 Jira Configuration:
   Project URL   — e.g. https://yourcompany.atlassian.net :
   Project key   — e.g. PROJ :
   Sprint/Filter — e.g. "Sprint 12", "current sprint", or press Enter for all open stories:
```

Store: `jira_url`, `jira_project_key`, `jira_sprint_filter`.

Then ask Figma configuration:
```
🎨 Figma Configuration:
   File URL      — e.g. https://www.figma.com/file/XXXX/Project-Name :
   Page name     — press Enter to use all pages:
   Frames        — comma-separated frame names, or press Enter for all:
```

Store: `figma_file_url`, `figma_page_name`, `figma_frames`.

If input_source is "files", print:
```
📂 Scanning input/ for UI documentation files...
```
(Proceed to STEP 4 — testing tool, output format, depth, and special requests are still required.)

---

## STEP 4 — Choose Testing Tool

Ask:
```
🔧 Which UI testing tool or framework are you targeting?

   1. Playwright (TypeScript/JS)  — modern browser automation
   2. Cypress                     — JS end-to-end testing
   3. Selenium WebDriver (Java)   — Java-based browser automation
   4. Appium                      — mobile UI testing (iOS/Android)
   5. WebdriverIO                 — JS multi-platform testing
   6. Puppeteer                   — Node.js Chrome automation
   7. Multiple / Other            — specify your stack

   Enter a number or type your stack:
```

Map to `testing_tool` string. Default: `"Playwright (TypeScript)"`.

---

## STEP 5 — Choose Output Format

Ask:
```
📄 Output format for the test report?

   1. Excel (.xlsx)  [DEFAULT] — color-coded workbook with per-QA sheets
   2. Word  (.docx)            — structured document for email sharing

   Enter 1 or 2 (default = 1):
```

Set `output_format = "excel"` or `"word"`.

---

## STEP 6 — Special Requests

Ask:
```
💬 Any specific requests before we start?

   Examples:
   • "Focus only on accessibility tests"
   • "Skip visual regression tests"
   • "Test all form validations on the registration screen"
   • "Include mobile viewport tests for all screens"
   • "Prioritize screens: Login, Registration, Checkout"

   Type your request, or press Enter to use defaults:
```

Store as `special_requests`. If non-empty, confirm: `✓ Special requests noted: "<special_requests>"`

---

## STEP 7 — Testing Techniques & Depth

Ask:
```
🧪 Which UI testing techniques should be applied?

   Positive, Negative, and Edge Cases are always included.
   Default (press Enter): Form Validation + Navigation + Visual

   Available techniques:
   1.  Form Validation          — input rules, submission behavior, error messages
   2.  Navigation Testing       — routing, links, breadcrumbs, back/forward
   3.  Visual / Layout          — element visibility, layout, responsive design
   4.  Accessibility            — WCAG, keyboard nav, screen reader compatibility
   5.  State / Data Testing     — empty states, loading states, error states
   6.  Cross-browser            — Chrome, Firefox, Safari, Edge
   7.  Mobile / Responsive      — viewport breakpoints, touch interactions
   8.  Error Handling           — network errors, timeouts, server error pages
   9.  Performance              — page load, lazy loading, animation
   10. Security (UI)            — XSS in forms, sensitive data in DOM, CSRF
   11. All techniques (exhaustive)

   Enter numbers (e.g. "1,2,4"), describe your needs, or press Enter for defaults:
```

Map selection to `techniques` string:
- Empty → `"Form Validation, Navigation, Visual"`
- Numbers → map: 1→Form Validation, 2→Navigation, 3→Visual, 4→Accessibility, 5→State/Data, 6→Cross-browser, 7→Mobile/Responsive, 8→Error Handling, 9→Performance, 10→Security (UI); always append Positive/Negative/Edge Case
- "11" / "all" → `"All (Form Validation, Navigation, Visual, Accessibility, State/Data, Cross-browser, Mobile/Responsive, Error Handling, Performance, Security)"`

Then ask:
```
📊 Test generation depth?

   1. Low    — happy path + basic negatives              (~8–12 tests/screen)
   2. Medium — balanced coverage with validations        (~12–20 tests/screen) [DEFAULT]
   3. High   — exhaustive: all techniques, full depth    (~20–30+ tests/screen)

   Enter 1, 2, or 3 (default = 2):
```

- `1` / `low`  → `depth_level = "low"`
- `3` / `high` → `depth_level = "high"`
- anything else / Enter → `depth_level = "medium"`

Confirm:
```
✓ Techniques : <techniques>
  Depth      : <depth_level>
```

---

## STEP 7b — Test Suite Type

Ask:
```
🎯 What type of test suite are you generating?

   1. Regression  — full suite: functional + accessibility/visual agents  [DEFAULT]
   2. Smoke       — critical paths: happy path + High priority only, low depth
   3. Sanity      — after-fix check: positive + targeted negatives, low depth
   4. Custom      — define your own scope

   Enter 1, 2, 3, or 4 (default = 1):
```

Wait for reply. Set `suite_type` and apply overrides:

| Choice | `suite_type` | Depth override | Technique override | Agent mode |
|--------|-------------|----------------|-------------------|------------|
| 1 / regression / Enter | `"regression"` | — keep as set | — keep as set | Dual-agent |
| 2 / smoke | `"smoke"` | force `"low"` | force `"Positive, Navigation"` | Functional only |
| 3 / sanity | `"sanity"` | force `"low"` | force `"Positive, Negative, Form Validation"` | Functional only |
| 4 / custom | `"custom"` | — keep as set | — keep as set | Dual-agent |

For `"custom"`, also ask:
```
📝 Describe your custom scope (e.g. "only Login and Register screens", "skip visual tests", "a11y focus"):
```
Store as `suite_scope`.

After setting, confirm:
```
✓ Suite type : <suite_type>
  Agent mode : Dual-agent (Functional + Accessibility/Visual) | Functional only
  Effective  : Depth=<depth_level>  Techniques=<techniques>
```

---

## STEP 8 — Collect Inputs

### 8a. Scan input/ for any files
Run `ls input/` and read ALL files found (skip `.gitkeep`). Note each filename.

Print:
```
📂 Input files found:
   • <filename>  (<N> lines)
   ...
```

### 8b. Fetch from Figma MCP (if input_source is "mcp" or "mixed")

If Figma MCP tools are available:
- Use Figma MCP to fetch the file at `figma_file_url`
- List all frames on `figma_page_name` (or all pages if not specified)
- For each frame matching `figma_frames` filter (or all): fetch node details
- Store the result as `figma_data` (JSON or structured text)

If Figma MCP is NOT available but source is "mcp":
```
⚠ Figma MCP not available. Check that @figma/mcp is configured in .claude/settings.json
  and FIGMA_API_KEY environment variable is set.
  Falling back to input/ files for design specs.
```

### 8c. Fetch from Jira MCP (if input_source is "mcp" or "mixed")

If Jira MCP tools are available:
- Search for stories: JQL = `project = <jira_project_key> AND sprint = "<jira_sprint_filter>" AND issuetype = Story ORDER BY created ASC`
  (if sprint_filter is empty: `project = <jira_project_key> AND issuetype = Story AND status != Done`)
- For each story: fetch issue key, summary, description, acceptance criteria (custom field or description body)
- Store as `jira_data`

If Jira MCP is NOT available but source is "mcp":
```
⚠ Jira MCP not available. Check that mcp-atlassian is configured in .claude/settings.json
  and JIRA_URL / JIRA_USERNAME / JIRA_API_TOKEN environment variables are set.
  Falling back to user_story.md from input/ folder.
```

### 8d. Extract mandatory data

Extract from all available sources:
- `project_name` — from config.json or ask
- `base_url` — from config.json (the app URL, e.g. https://app.example.com)
- `qa_team_members` — from config.json `qa_team.members`
- `distribution_strategy` — from config.json, default `"equal"`
- `user_stories` — from Jira or user_story.md
- `screens` — from Figma frames or screens.md

### 8e. Ask for ONLY what is missing

If any of these are absent, ask ONE consolidated question:
| Item | Missing if... |
|------|--------------|
| Project name | not found or generic |
| QA team members | empty or `["QA_1","QA_2"]` |
| At least 1 screen | no screen definitions found |
| At least 1 user story | no stories found |

---

## STEP 9 — Create Session

Generate session ID: `session_YYYYMMDD_HHMMSS_ui`

Run: `mkdir -p output/<session_id>`

Write `output/<session_id>/session.json`:
```json
{
  "session_id": "<session_id>",
  "test_mode": "ui",
  "started_at": "<ISO timestamp>",
  "status": "running",
  "project_name": "<project>",
  "base_url": "<url>",
  "testing_tool": "<tool>",
  "output_format": "<excel|word>",
  "techniques": "<techniques>",
  "depth_level": "<depth_level>",
  "suite_type": "<suite_type>",
  "input_source": "<mcp|files|mixed>",
  "figma_file_url": "<url or empty>",
  "jira_project_key": "<key or empty>",
  "qa_team": ["<member1>", "<member2>"],
  "distribution_strategy": "<strategy>",
  "screens_count": "<N>",
  "stories_count": "<N>"
}
```

Print:
```
✓ Session created: <session_id>
  Mode     : UI Test Generation
  Project  : <project>
  App URL  : <base_url>
  Tool     : <testing_tool>
  Source   : <input_source>
  Screens  : <N> screens found
  Stories  : <N> stories found
  Depth    : <depth_level>
  Team     : <members> (<N> members)
```

---

## STEP 10 — Analyze UI Inputs (Delegated to ui-input-analyzer)

Print: `[1/4] Analyzing UI inputs...`

Spawn the `ui-input-analyzer` agent with this prompt:

```
Analyze the following UI inputs and return a complete analysis JSON.

Input source: <mcp/files/mixed>

Figma data (from MCP or file):
<paste figma_data here — JSON or structured frame descriptions — or "not available">

Jira stories (from MCP or file):
<paste jira_data here — JSON or story text — or "not available">

Input files available:
<list each file path from input/ directory>

Context:
  Session ID   : <session_id>
  Project name : <project_name>
  Base URL     : <base_url>
  Testing tool : <testing_tool>

Return ONLY the raw JSON object starting with { and ending with }.
```

Extract the JSON from the response.
- Set `analysis["session_id"] = session_id`
- If invalid JSON, retry ONCE with: "Your previous response was not valid JSON. Return only a raw JSON object starting with { and ending with }."

Write `output/<session_id>/analysis.json`.

Print: `[Analysis] Written: <N> screens, <N> stories, <N> navigation flows identified`

---

## STEP 11 — Generate UI Test Cases (Parallel Batches of 3)

Print:
```
[2/4] Generating UI test cases...
      Parallel mode: 3 screens per batch — prevents timeout
      Total screens: <N>  |  Total batches: <ceil(N/3)>
```

Maintain:
- `all_test_cases = []`
- `tc_counters = {}` — `{ "US_1": 0, "US_2": 0, ... }` per story

Group all screens from `analysis.json` into batches of 3.

**For EACH BATCH:**

### 11a. Announce the batch
Print: `      Batch N/M: launching parallel agents for <SCR_XX>, <SCR_YY>, <SCR_ZZ>`

### 11b. Build prompt for each screen in the batch

**Dual-agent strategy (Regression / Custom):**
- **Agent A** → `ui-screen-test-generator` — functional tests (Positive, Negative, Form Validation, Navigation, Edge Case, BVA, EP, BDD, Data-Driven, Pairwise)
- **Agent B** → `ui-accessibility-visual-generator` — non-functional tests (Accessibility, Visual, Cross-browser, Mobile/Responsive, State/Data, Error Handling, Performance, Security)
- Technique split: compute `functional_techniques` = intersection of `<techniques>` with {Positive, Negative, Form Validation, Navigation, Edge Case, BVA, EP, BDD, Data-Driven, Pairwise}; compute `a11y_techniques` = intersection of `<techniques>` with {Accessibility, Visual, Cross-browser, Mobile/Responsive, State/Data, Error Handling, Performance, Security}
- Agent A TC_IDs start at `tc_counters[us] + 1` (range 001–099 for functional)
- Agent B TC_IDs start at `tc_counters[us] + 100` (range 100–120 for a11y/visual)
- **Smoke / Sanity only**: spawn Agent A only (no Agent B — functional validation only)

**— Agent A prompt (target: ui-screen-test-generator) —**

For each screen, build:

```
Generate UI test cases for this single screen. Return ONLY a raw JSON array — no markdown, no explanation.

Screen:
  ID         : <SCR_NN>
  Name       : <screen_name>
  Route      : <route>
  Type       : <form|list|modal|dashboard|navigation|landing|detail|wizard|settings|other>
  Story      : <US_N or Jira key>

Components on this screen:
<for each component: "  - ComponentName (type: button|input|link|etc)">

Form fields (if applicable):
<for each form_field: "  - fieldName (type, required: true/false) — constraints: minLength=N, maxLength=N, pattern=...">

Navigation links:
<for each navigation_link: "  - Label → /route [condition: ...]">

Interactions available: <type, click, submit, navigate, scroll, hover, ...>

Error states: <list of known error messages/states>
Loading states: <list>
Empty states: <list>

Figma annotations / design notes:
<figma_annotations and accessibility_notes>

Business rules applying to this screen:
<for each business_rule with this screen in applies_to_screens: "  - BR_NN: description">
(write "none" if no rules)

BVA boundaries for fields on this screen:
<for each bva_boundary matching this screen: "  - field: min_length=N, max_length=N">
(write "none" if no boundaries)

Navigation flows from this screen:
<for each flow with from=this screen: "  - trigger → destination [condition]">

Security surface: vulnerable_fields=<list>, risks=<list>

Testing tool: <testing_tool>
Techniques: <functional_techniques>
Depth: <depth_level>

TC_ID prefix: TC_<US_N>_ starting at <tc_counters[us]+1>
(Use first story for this screen. Start numbering from this exact number.)

Coverage requirements:
- LOW:    Positive×2, Negative×2, Edge×2, 1 form validation per required field
- MEDIUM: Positive×3, Negative×3, Edge×2, Full form validation, Navigation×2, Visual×1
- HIGH:   Positive×4+, Negative×5+, Edge×3+, All field validations, Navigation×3+, Visual×2, Accessibility×2+

Test_Steps format — write ALL applicable tool syntaxes separated by \n:
  Playwright: await page.goto('/route'); await page.fill('[name="field"]', 'value'); await page.click('[data-testid="btn"]'); await expect(page).toHaveURL('/next');
  Cypress: cy.visit('/route'); cy.get('[name="field"]').type('value'); cy.get('[data-testid="btn"]').click(); cy.url().should('include', '/next');
  Selenium: driver.get(BASE+"/route"); driver.findElement(By.name("field")).sendKeys("value"); driver.findElement(By.cssSelector("[data-testid='btn']")).click();
  Appium: driver.findElement(MobileBy.AccessibilityId("field")).sendKeys("value"); driver.findElement(MobileBy.AccessibilityId("btn")).click();

Return format — a raw JSON array only, 14 fields per element:
[
  ["TC_US1_001", "US_1", "LOGIN — Valid credentials (Positive)", "Login Screen (/login)", "SUBMIT",
   "App is loaded, user is not authenticated",
   "Playwright: await page.goto('/login');\nawait page.fill('[name=\"email\"]', 'user@example.com');\nawait page.fill('[name=\"password\"]', 'Pass@1234');\nawait page.click('[data-testid=\"login-btn\"]');\nawait expect(page).toHaveURL('/dashboard');\nCypress: cy.visit('/login');\ncy.get('[name=\"email\"]').type('user@example.com');",
   "Pass", "User is redirected to /dashboard, welcome message displayed", "Positive", "High", "TBD", "", ""],
  ...
]

Special requests from user: <special_requests or "None">

Generate the right number of tests for the depth (low: 8–12, medium: 12–20, high: 20–30+).
Return ONLY the JSON array starting with [ and ending with ].
```

**— Agent B prompt (target: ui-accessibility-visual-generator) — Regression/Custom only —**

For each screen (same batch), also build a second prompt:

```
Generate accessibility and visual test cases for this single screen. Return ONLY a raw JSON array — no markdown, no explanation.

Screen:
  ID         : <SCR_NN>
  Name       : <screen_name>
  Route      : <route>
  Type       : <form|list|modal|dashboard|navigation|landing|detail|wizard|settings|other>
  Story      : <US_N or Jira key>

Components on this screen:
<for each component: "  - ComponentName (type: button|input|link|etc)">

Form fields (if applicable):
<for each form_field: "  - fieldName (type, required: true/false) — constraints: minLength=N, maxLength=N, pattern=...">

Figma annotations / design notes:
<figma_annotations and accessibility_notes>

Business rules applying to this screen:
<for each business_rule with this screen in applies_to_screens: "  - BR_NN: description">
(write "none" if no rules)

Error states: <list of known error messages/states>
Loading states: <list>
Empty states: <list>

Security surface: vulnerable_fields=<list>, risks=<list>

Testing tool: <testing_tool>
Techniques: <a11y_techniques>
Depth: <depth_level>

TC_ID prefix: TC_<US_N>_ starting at <tc_counters[us]+100>
(Start numbering from this exact number — reserved range for accessibility/visual tests.)

Test_Steps format — write ALL applicable tool syntaxes separated by \n:
  Playwright: await page.goto('/route'); await page.keyboard.press('Tab'); await expect(page.locator('[aria-label="submit"]')).toBeFocused();
  Cypress: cy.visit('/route'); cy.get('[role="button"]').focus(); cy.focused().should('have.attr', 'aria-label');
  Selenium: driver.get(BASE+"/route"); driver.findElement(By.tagName("body")).sendKeys(Keys.TAB); assertEquals(driver.switchTo().activeElement().getAttribute("role"), "button");
  Appium: driver.findElement(MobileBy.AccessibilityId("element")).click();

Return ONLY the raw JSON array starting with [ and ending with ].
If none of the Techniques match your coverage scope, return [].
```

### 11c. Launch ALL agents in this batch SIMULTANEOUSLY
**Send all agent calls for this batch in a single response (parallel tool calls).**
- **Regression/Custom**: up to 6 agents per batch (3 screens × Agent A + Agent B)
- **Smoke/Sanity**: up to 3 agents per batch (3 screens × Agent A only)
- Agent B targets `ui-accessibility-visual-generator`

### 11d. Collect and process results
- Valid JSON array → append to `all_test_cases`; update `tc_counters[us] = max(tc_counters[us], highest_TC_number_seen_for_that_story)`
- Invalid JSON → retry ONCE
- Still invalid → log warning, continue

### 11e. Write checkpoint after each batch
Write `output/<session_id>/checkpoint_batch_<N>.json`:
```json
{ "batch": N, "completed_screens": ["SCR_01", "SCR_02"], "total_so_far": <N>, "cases": <all_test_cases> }
```

### 11f. Print batch summary
Print: `      ✓ Batch N/M complete: +<N_new> test cases (running total: <total>)`

---

### After all batches — TC_ID Renumbering

Before writing test_cases.json, renumber all TC_IDs sequentially to remove gaps caused by dual-agent ID allocation:
1. Group `all_test_cases` by `User_Story` (field index 1)
2. Within each group, sort lexicographically by TC_ID (field index 0)
3. Renumber in order: `TC_USX_001`, `TC_USX_002`, `TC_USX_003`, ...
4. Replace field index 0 in each test case with the new ID

After all batches complete, write `output/<session_id>/test_cases.json`:
```json
{
  "session_id": "...",
  "test_mode": "ui",
  "generated_at": "<ISO timestamp>",
  "testing_tool": "...",
  "total_count": <N>,
  "technique_counts": {
    "Positive": 0, "Negative": 0, "Edge Case": 0,
    "Form Validation": 0, "Navigation": 0, "Visual": 0,
    "Accessibility": 0, "Cross-browser": 0, "Security": 0
  },
  "user_stories": ["US_1", "US_2"],
  "test_cases": [ ...all_test_cases... ]
}
```

Print:
```
[2/4] UI test cases generated.
      Total : <N>
      ┌──────────────────────┬───────┐
      │ Technique            │ Count │
      ├──────────────────────┼───────┤
      │ Positive             │   N   │
      │ Negative             │   N   │
      │ Edge Case            │   N   │
      │ Form Validation      │   N   │
      │ Navigation           │   N   │
      │ Visual               │   N   │
      │ Accessibility        │   N   │
      │ Cross-browser        │   N   │
      │ Security (UI)        │   N   │
      └──────────────────────┴───────┘
```

---

## STEP 12 — Distribute Test Cases (Delegated to api-distributor)

Print: `[3/4] Distributing test cases...`

Spawn the `api-distributor` agent with this prompt:

```
Distribute these test cases across the QA team and return the complete distributed_tests.json.

Session ID: <session_id>
Project: <project_name>
Base URL: <base_url>
Testing tool: <testing_tool>
Distribution strategy: <distribution_strategy>
QA team: <JSON array of member names>
User stories: <JSON array of story IDs>
Generated at: <ISO timestamp>

Test cases (JSON array):
<paste the full all_test_cases array here>

Return ONLY the raw JSON object starting with { and ending with }.
```

Write `output/<session_id>/distributed_tests.json`.

Print:
```
[3/4] Distribution done.
      <QA1> : N tests
      <QA2> : N tests
```

---

## STEP 13 — Generate Report

### If output_format = "excel"
Print: `[4/4] Excel Reporter running...`

Spawn `api-excel-reporter` agent:
```
Session ID: <session_id>
Working directory: <absolute path to project root>
Input JSON: output/<session_id>/distributed_tests.json
Output XLSX: output/<session_id>/UI_Test_Cases_<session_id>.xlsx

Run: python scripts/generate_excel.py "output/<session_id>/distributed_tests.json" "output/<session_id>/UI_Test_Cases_<session_id>.xlsx"
If python not found, try python3.
Verify the .xlsx file exists and report its size.
```

### If output_format = "word"
Spawn `api-word-reporter` agent similarly, output file: `UI_Test_Cases_<session_id>.docx`.

---

## STEP 14 — Final Summary

Update `output/<session_id>/session.json` — set `"status": "completed"`.

Delete checkpoint files: run `rm -f output/<session_id>/checkpoint_batch_*.json`

Print:
```
╔══════════════════════════════════════════════════════════════════╗
║                  UI TEST PIPELINE COMPLETE                       ║
╠══════════════════════════════════════════════════════════════════╣
║  File : output/<session_id>/UI_Test_Cases_<session_id>.xlsx     ║
╠══════════════════════════════════════════════════════════════════╣
║  Total UI test cases  :  N                                      ║
║  Positive         : N  │  Form Validation : N                   ║
║  Negative         : N  │  Navigation      : N                   ║
║  Edge Case        : N  │  Visual          : N                   ║
║  Accessibility    : N  │  Cross-browser   : N                   ║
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

- `clear` → run `python scripts/cleanup_output.py --session output/<session_id>` then print "✅ Session cleared."
- anything else → print `✅ Files kept at output/<session_id>/`

---

## RECOVERY MODE — Resume from Checkpoint

If interrupted and checkpoint files exist but no `test_cases.json`:
1. Find latest checkpoint file
2. Load `all_test_cases` from `cases` field
3. Determine processed screens from `completed_screens`
4. Continue from first unprocessed screen
5. Print: `↺ Resuming from checkpoint: <N> test cases already generated, continuing from SCR_NN`

---

## CRITICAL RULES

1. **YOU write all files** — never delegate writing session.json, analysis.json, test_cases.json, distributed_tests.json.
2. **Parallel batches of 3** — launch all 3 screen agents simultaneously per batch.
3. **ui-input-analyzer handles parsing** — spawn it once for STEP 10.
4. **api-distributor handles assignment** — spawn it once for STEP 12.
5. **Write checkpoints** — after every batch in STEP 11.
6. **Always ask before clearing** — never delete sessions without confirmation.
7. **Retry once on failure** — invalid/empty JSON gets one retry.
8. **tc_counters tracks numbering** — update after each batch to avoid duplicate TC_IDs.
