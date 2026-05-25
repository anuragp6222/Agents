# TestCaseArchitect 🧪

> AI-powered test case generator that transforms user stories into comprehensive, classified test cases using professional QA testing techniques.

## What This Does

TestCaseArchitect is a multi-agent AI system that takes a **user story** as input and generates:

- **UI Test Cases** — Browser interactions, form validations, navigation, accessibility
- **API Test Cases** — Endpoint testing, request/response, auth, errors, security

Each test case includes:
- Edge cases & error scenarios
- Boundary Value Analysis (BVA)
- Equivalence Partitioning (EP)
- Decision Table-based tests
- State Transition tests
- Error Guessing (senior QA intuition)
- Security testing patterns

Every test case is classified by:
- **Priority**: P0 (Critical) → P3 (Low)
- **Type**: Functional, Security, Performance, Usability, etc.
- **Technique**: BVA, EP, Decision Table, State Transition, Error Guessing
- **Category**: Smoke, Sanity, Regression, Critical Path, Extended
- **Approach**: Black Box, White Box, Grey Box

---

## How to Use

### 1. Prepare Your Input
Place your user story file(s) in `inputs/user-stories/` OR paste directly in chat.

### 2. Start a Session
Open GitHub Copilot Chat and the agent will:
1. Analyze your user story
2. Ask if you want UI tests, API tests, or both
3. Generate comprehensive test cases with all techniques applied
4. Classify every test case
5. Deliver organized output files

### 3. Collect Your Output
Find generated files in `outputs/`:
- `ui-test-cases.md` — All UI test cases
- `api-test-cases.md` — All API test cases
- `test-design-artifacts.md` — BVA tables, EP classes, Decision Tables
- `test-case-summary.md` — Statistics, traceability, execution order

---

## Project Structure

```
test-case-generator/
├── .github/
│   ├── copilot-instructions.md          # Master operating instructions
│   └── instructions/
│       ├── hooks.instructions.md        # Lifecycle event hooks
│       └── skills.instructions.md       # Agent skill registry
├── .copilot/
│   └── agents/
│       ├── user-story-analyzer.agent.md # Parses user stories
│       ├── technique-selector.agent.md  # Selects & applies techniques
│       ├── ui-test-writer.agent.md      # Generates UI test cases
│       ├── api-test-writer.agent.md     # Generates API test cases
│       ├── classification-agent.agent.md # Classifies all test cases
│       └── deliverables-packager.agent.md # Packages final output
├── context/
│   └── session-context.json             # Session state (auto-managed)
├── inputs/
│   └── user-stories/                    # Drop your user stories here
│       └── README.md
├── outputs/                             # Generated test cases appear here
│   └── README.md
└── README.md                            # This file
```

---

## Testing Techniques Applied

| Technique | Description | When Applied |
|-----------|-------------|-------------|
| **Boundary Value Analysis** | Tests at min, max, and boundary edges | Fields with numeric/length constraints |
| **Equivalence Partitioning** | Tests representative values from valid/invalid classes | All input fields |
| **Decision Tables** | Tests all condition combinations | Complex business rules |
| **State Transition** | Tests valid and invalid state changes | Workflow features |
| **Error Guessing** | Tests based on common failure patterns | All areas (security, input, network) |
| **Exploratory** | Tests creative, unexpected scenarios | Edge cases |

---

## Classification System

### Test Categories Explained

| Category | Purpose | When to Run | % of Suite |
|----------|---------|-------------|-----------|
| **Smoke** | Build acceptance — can we continue? | Every build | 10-15% |
| **Sanity** | Quick check on specific change | After each fix | 5-10% |
| **Regression** | Full coverage — nothing broken | Every release | 60-70% |
| **Critical Path** | Business-critical end-to-end | Key milestones | 15-20% |
| **Extended** | Edge cases, deep validation | Pre-release | 10-15% |

### Testing Approaches

| Approach | Knowledge Required | Typical Use |
|----------|-------------------|-------------|
| **Black Box** | No internal knowledge | UI tests, functional tests |
| **White Box** | Code structure knowledge | Unit tests, branch coverage |
| **Grey Box** | Partial internals (API contracts, DB) | API tests, integration tests |

---

## Requirements

- GitHub Copilot with Agent mode enabled
- VS Code with Copilot extension
- No additional dependencies needed (pure AI agent system)

---

## Tips for Best Results

1. **Be specific in user stories** — Include field constraints, business rules, and acceptance criteria
2. **Use Given/When/Then** format for acceptance criteria when possible
3. **Mention constraints explicitly** — "Password must be 8-128 characters" gives better BVA tests than "Password field"
4. **Include API details if known** — Method, path, request/response structure
5. **Specify NFRs** — Performance requirements, security needs, browser support

---

## License

Internal tool — modify and extend as needed for your QA team.
