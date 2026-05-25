# User Stories Input Directory

Place your user story files here for TestCaseArchitect to analyze.

## Accepted Formats
- `.md` — Markdown (recommended)
- `.txt` — Plain text
- `.docx` — Word documents
- `.json` — Structured JSON format
- `.yaml` — YAML format

## Recommended User Story Structure

For best results, include:

### Minimum Required:
- **Role**: As a [type of user]
- **Goal**: I want to [action/feature]
- **Acceptance Criteria**: List of testable conditions

### Ideal (for best test case generation):
- **Epic/Feature name**
- **Description**: Detailed explanation
- **Acceptance Criteria** with Given/When/Then format
- **Business Rules**: Specific rules/logic
- **Field Constraints**: Min/max, formats, required vs optional
- **API Endpoints**: If known (method, path, params)
- **Workflows/States**: If the feature involves status changes
- **Non-Functional Requirements**: Performance, security, usability

## Example User Story Format

```markdown
# US_001: User Login

**Epic:** Authentication
**Role:** Registered User
**Goal:** I want to log into the application
**Benefit:** So that I can access my personalized dashboard

## Acceptance Criteria:
- AC_1: User can login with valid email and password
- AC_2: System shows error for invalid credentials
- AC_3: Account locks after 5 failed attempts
- AC_4: Password field is masked
- AC_5: "Remember me" checkbox keeps session for 30 days

## Fields:
- Email: required, valid email format, max 254 chars
- Password: required, 8-128 chars, masked
- Remember me: optional, checkbox, default unchecked

## Business Rules:
- BR_1: After 5 consecutive failed login attempts, lock account for 30 minutes
- BR_2: Successful login resets the failed attempt counter
- BR_3: Locked accounts cannot login even with correct credentials
```
