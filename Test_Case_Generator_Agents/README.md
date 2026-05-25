# API Test Case Generator — Multi-Agent Pipeline

A Claude Code-powered pipeline that reads your API specification from input files and generates a professional, exhaustive Excel test plan using **BVA · EP · Decision Table · State Transition · Security · Positive · Negative · Edge Case** testing techniques.

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Step-by-Step Guide](#step-by-step-guide)
- [Input Files Reference](#input-files-reference)
- [Pipeline Overview](#pipeline-overview)
- [Excel Output](#excel-output)
- [Testing Techniques](#testing-techniques)
- [Commands](#commands)
- [FAQ](#faq)

---

## Prerequisites

| Requirement | Version | Check |
|---|---|---|
| [Claude Code](https://claude.ai/code) | Latest | `claude --version` |
| Python | 3.8+ | `python --version` |
| openpyxl | Auto-installed | — |

> openpyxl is installed automatically on first run. No manual setup needed.

---

## Project Structure

```
project/
│
├── input/                          ← YOU FILL THESE BEFORE RUNNING
│   ├── config.json                 ← project settings, team, distribution strategy
│   ├── user_story.md               ← user stories with acceptance criteria
│   ├── endpoints.md                ← full API endpoint specification
│   └── business_rules.md           ← state machine, global rules, security rules
│
├── .claude/
│   ├── agents/
│   │   └── test_case_generator/    ← 4 chained sub-agents
│   │       ├── api-story-analyzer.md
│   │       ├── api-test-designer.md
│   │       ├── api-test-distributor.md
│   │       └── api-excel-reporter.md
│   ├── skills/
│   │   ├── generate-api-tests.md   ← main pipeline skill
│   │   └── clear-api-tests.md      ← output cleanup skill
│   └── settings.json
│
├── scripts/
│   ├── generate_excel.py           ← Excel workbook builder
│   ├── cleanup_output.py           ← output folder cleaner
│   └── check_session.py            ← session status checker
│
├── output/                         ← generated files land here (never auto-deleted)
│   └── session_YYYYMMDD_HHMMSS/
│       ├── session.json
│       ├── analysis.json
│       ├── test_cases.json
│       ├── distributed_tests.json
│       └── API_Test_Cases_session_YYYYMMDD_HHMMSS.xlsx
│
└── README.md
```

---

## Quick Start

```
1. Fill input/config.json         ← team, base URL, auth type
2. Fill input/user_story.md       ← your user stories + acceptance criteria
3. Fill input/endpoints.md        ← API endpoints with field constraints
4. Fill input/business_rules.md   ← optional but improves accuracy
5. Open Claude Code in this folder
6. Type:  /generate-api-tests
7. Open output/session_.../API_Test_Cases_....xlsx
```

---

## Step-by-Step Guide

### 1. Open Claude Code

Open a terminal in this project folder and launch Claude Code:

```bash
claude
```

Or open the folder in the Claude Code desktop app / VS Code extension.

---

### 2. Fill `input/config.json`

Open `input/config.json` and replace every placeholder value:

```json
{
  "project_name": "Travel Agency API",
  "sprint": "Sprint 1",
  "base_url": "https://api.travelagency.com/v1",
  "auth_type": "Bearer Token",
  "auth_header": "Authorization: Bearer <token>",
  "qa_team": {
    "size": 2,
    "members": ["Alice", "Bob"]
  },
  "distribution_strategy": "equal"
}
```

**Distribution strategy options:**

| Value | What it does |
|---|---|
| `equal` | Round-robin — same number of tests per person |
| `by_endpoint` | Each tester owns specific endpoints |
| `by_test_type` | Split by Positive/Negative/Security etc. |
| `by_user_story` | Each tester owns complete user stories |

---

### 3. Fill `input/user_story.md`

Write one section per user story. The acceptance criteria are critical — each criterion becomes multiple test cases:

```markdown
## US_1 — User Registration

**As a** new visitor
**I want to** create an account with email and password
**So that** I can access the platform

### Acceptance Criteria
- [ ] AC1: firstName, lastName, email, password are all required
- [ ] AC2: Email must be valid format and globally unique
- [ ] AC3: Password must be 8–64 chars, ≥1 uppercase, ≥1 digit, ≥1 special char
- [ ] AC4: On success return 201 with confirmation message
- [ ] AC5: On duplicate email return 409
- [ ] AC6: Password must never appear in any response
```

---

### 4. Fill `input/endpoints.md`

Describe every endpoint with exact constraints. **The more precise, the more accurate the tests:**

```markdown
## POST /auth/sign-up

**User Story**: US_1
**Description**: Register a new user account
**Auth Required**: No

### Request Body (JSON)
| Field     | Type   | Required | Constraints                                      |
|-----------|--------|----------|--------------------------------------------------|
| firstName | string | Yes      | 1–100 chars, no whitespace-only                  |
| email     | string | Yes      | Valid email format, globally unique              |
| password  | string | Yes      | 8–64 chars, ≥1 uppercase, ≥1 digit, ≥1 special  |

### Responses
| Status | Condition              |
|--------|------------------------|
| 201    | User created           |
| 400    | Validation error       |
| 409    | Email already exists   |
```

---

### 5. Fill `input/business_rules.md` *(optional but recommended)*

Add global rules, state machines, and security requirements that apply across multiple endpoints.

---

### 6. Run the pipeline

In Claude Code, type:

```
/generate-api-tests
```

Claude will:
- Read all 4 input files
- Ask only for anything still blank or placeholder (nothing if files are complete)
- Chain through 4 agents automatically
- Print progress for each stage
- Output the Excel file path when done

---

### 7. Open your Excel file

Navigate to:
```
output/session_YYYYMMDD_HHMMSS/API_Test_Cases_session_YYYYMMDD_HHMMSS.xlsx
```

Open in Microsoft Excel or Google Sheets.

---

## Input Files Reference

### `config.json` — Key Fields

| Field | Required | Description |
|---|---|---|
| `project_name` | Yes | Appears in Excel header |
| `base_url` | Yes | API base URL |
| `auth_type` | Yes | Authentication method |
| `qa_team.members` | Yes | Exact names used in Excel sheets |
| `distribution_strategy` | Yes | How tests are split |
| `additional_notes` | No | Global context for test designer |

---

### `user_story.md` — Tips

- Use the `US_N` ID format exactly — agents use it to group tests
- Write acceptance criteria as specific, testable statements
- Include edge cases in the Notes section
- The more ACs you write, the more complete the test coverage

---

### `endpoints.md` — Tips

- Always specify exact min/max for every constrained field
- List every enum value explicitly
- Include example request bodies
- Specify what must and must not appear in responses
- Link every endpoint to a `User Story: US_N`

---

### `business_rules.md` — Tips

- Document your state machine transitions explicitly
- Include invalid transitions — these become test cases
- List security requirements (brute-force, IDOR, token expiry)
- Note any calculation rules (e.g. `freeCancelDate = startDate - 10 days`)

---

## Pipeline Overview

```
/generate-api-tests
       │
       ▼  reads input/ files, fills gaps interactively
[Orchestrator Skill]
       │
       ▼  extracts BVA boundaries, EP partitions, state machine, auth matrix
[1/4  api-story-analyzer]  →  output/session/analysis.json
       │
       ▼  generates tests for EVERY technique + mandatory self-review loop
[2/4  api-test-designer]   →  output/session/test_cases.json
       │
       ▼  assigns tests to team members by chosen strategy
[3/4  api-test-distributor] → output/session/distributed_tests.json
       │
       ▼  runs generate_excel.py, produces .xlsx
[4/4  api-excel-reporter]  →  output/session/API_Test_Cases_*.xlsx
```

Each agent writes a JSON file that the next agent reads — full traceability from input to output.

---

## Excel Output

The generated workbook contains these sheets:

| Sheet | Contents |
|---|---|
| **Summary** | Project info, technique breakdown, team distribution stats |
| **All Test Cases** | Every test case with color-coded method, type, priority, result |
| **[Member name]** | One sheet per QA team member with their assigned tests |
| **Test Techniques Guide** | Reference guide explaining BVA, EP, Decision Table, etc. |

### Column Reference

| Column | Description |
|---|---|
| TC ID | Unique ID — format `TC_USX_NNN` |
| User Story | Which US this test covers |
| Test Case Title | Descriptive title with technique in parentheses |
| Endpoint | API path |
| Method | HTTP verb (color-coded: GET=blue, POST=teal, PUT=orange, DELETE=red) |
| Preconditions | What must be true before running the test |
| Test Data / Request | Exact request body or query params |
| Expected Status | HTTP status code (color-coded: 2xx=green, 4xx=red) |
| Expected Behavior | Detailed expected outcome |
| Test Type | Technique used (color-coded per technique) |
| Priority | High / Medium / Low (color-coded) |
| Assigned QA | Team member name |
| Result | Pass / Fail / Blocked / Skipped — dropdown, fill during execution |
| Comments | Notes from test execution |

---

## Testing Techniques

| Technique | What It Tests |
|---|---|
| **Positive** | Happy path — system works with valid inputs |
| **Negative** | Error handling — system rejects invalid inputs gracefully |
| **BVA** | Values at exact boundaries (min-1, min, min+1, max-1, max, max+1) |
| **EP** | One representative test per equivalence class (valid + each invalid class) |
| **Decision Table** | All meaningful combinations of multiple conditions |
| **State Transition** | Valid + invalid state changes in stateful resources |
| **Security** | SQL injection, XSS, no-token, expired-token, IDOR |
| **Edge Case** | Unicode, whitespace, concurrent requests, pagination extremes |

---

## Commands

| Command | Description |
|---|---|
| `/generate-api-tests` | Run the full pipeline — reads input files, generates Excel |
| `/clear-api-tests` | Delete all files in `output/` (asks for confirmation first) |

---

## Output Folder Behavior

- **Never auto-cleared** — every run creates its own `session_YYYYMMDD_HHMMSS/` subfolder
- Old sessions are preserved so you can compare runs
- Run `/clear-api-tests` when you want to wipe all output
- Each session folder contains all intermediate JSON files + final Excel

---

## FAQ

**Q: Do I need to fill all 4 input files?**
`config.json`, `user_story.md`, and `endpoints.md` are required. `business_rules.md` is optional — the analyzer will infer rules from the endpoints if it is blank.

**Q: What if I leave some fields as placeholder?**
The skill detects unfilled placeholders and asks you for the real values before starting. You will never get a broken run from incomplete input.

**Q: Can I re-run for the same project with changes?**
Yes. Each run creates a new session folder. Old Excel files are never deleted. Update your input files and run `/generate-api-tests` again.

**Q: How many test cases will be generated?**
Roughly 15–25 test cases per endpoint depending on field count and complexity. A 6-endpoint API typically produces 90–150 test cases.

**Q: Can I add more team members?**
Yes — update `qa_team.members` in `config.json` and re-run. Each member gets their own Excel sheet.

**Q: The Excel file won't open / looks broken.**
Make sure openpyxl is installed: `pip install openpyxl`. Then re-run `/generate-api-tests`.

**Q: Can I run the Excel generator directly without the full pipeline?**
Yes, if you have a `distributed_tests.json` file:
```bash
python scripts/generate_excel.py path/to/distributed_tests.json path/to/output.xlsx
```
