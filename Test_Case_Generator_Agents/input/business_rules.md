# Business Rules & Constraints

<!--
  HOW TO FILL THIS FILE
  ─────────────────────
  This file captures rules that apply ACROSS multiple endpoints or
  that are too detailed to fit in endpoints.md.

  Every rule here becomes test cases. The more specific, the better.
-->

---

## Global Authorization Rules
<!-- Rules that apply to ALL or MOST protected endpoints -->
- [e.g. "All endpoints except /auth/* require a valid JWT in Authorization header"]
- [e.g. "JWT expires after 1 hour — expired tokens must be rejected with 401"]
- [e.g. "Users can only access their own resources — cross-user access returns 403 (IDOR)"]
- [e.g. "Admin role can access all user data; Customer role can only access own data"]

## Data Integrity Rules
<!-- Rules about how data must be stored and returned -->
- [e.g. "Passwords are never returned in any API response"]
- [e.g. "Emails are stored and compared in lowercase"]
- [e.g. "UUIDs are used for all resource IDs"]
- [e.g. "Timestamps are in ISO 8601 UTC format"]

## Validation Rules
<!-- Field-level rules that apply across multiple endpoints -->
- [e.g. "All string fields are trimmed of leading/trailing whitespace before validation"]
- [e.g. "Whitespace-only strings are treated as empty and rejected"]
- [e.g. "Input exceeding max length returns 400, not 500"]

## Business Logic Rules
<!-- Domain-specific constraints -->
- [e.g. "A booking cannot be made for a fully-booked tour (409)"]
- [e.g. "Booking date cannot be in the past (400)"]
- [e.g. "Free cancellation deadline = booking start date minus 10 days"]
- [e.g. "Guest count (adults + children) cannot exceed tour's totalMaxValue"]

## State Machine Rules
<!-- If any resource has lifecycle states, document them here -->

### [Resource Name, e.g. Booking] States
| State | Description |
|-------|-------------|
| PENDING | [e.g. "Booking created, awaiting travel agent confirmation"] |
| CONFIRMED | [e.g. "Travel agent has confirmed the booking"] |
| CANCELLED | [e.g. "Booking was cancelled by customer or agent"] |
| FINISHED | [e.g. "Tour date has passed"] |

### Valid Transitions
| From | To | Trigger | Who Can Trigger |
|------|----|---------|-----------------|
| PENDING | CONFIRMED | Agent approves | TRAVEL_AGENT |
| PENDING | CANCELLED | Customer or agent cancels | CUSTOMER, TRAVEL_AGENT |
| CONFIRMED | FINISHED | System — tour date passes | System |

### Invalid Transitions (must be rejected with 400/422)
| From | To | Reason |
|------|----|--------|
| FINISHED | CANCELLED | Cannot cancel a completed tour |
| CANCELLED | CONFIRMED | Cannot confirm a cancelled booking |

## Security Requirements
<!-- Security constraints the test designer must verify -->
- [e.g. "All string inputs must be sanitized — SQL injection must return 400, not 500"]
- [e.g. "XSS payloads in name fields must be rejected or sanitized, never stored raw"]
- [e.g. "Rate limiting: > 10 failed logins in 5 min must trigger 429 or lockout"]
- [e.g. "Error responses must NOT expose stack traces or DB details"]

## Performance / Edge Cases
- [e.g. "Empty list results return 200 with empty array, NOT 404"]
- [e.g. "Pagination beyond last page returns 200 with empty array"]
- [e.g. "Concurrent booking attempts for last slot: only one succeeds (race condition)"]
