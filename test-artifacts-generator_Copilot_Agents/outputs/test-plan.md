# Test Plan

## Travel Agency Operations System

| Field | Details |
|-------|---------|
| **Document Title** | Test Plan — Travel Agency Operations System |
| **Project Name** | Travel Agency Application |
| **Version** | 1.0 |
| **Date** | May 3, 2026 |
| **Status** | Draft |
| **Author** | QA Team |
| **Classification** | Internal |

---

## Revision History

| Version | Date | Author | Description |
|---------|------|--------|-------------|
| 1.0 | 03-May-2026 | QA Team | Initial version — complete test plan |

---

## Related Artifacts

| # | Document Name | Location |
|---|---------------|----------|
| 1 | System Description (project_desc.md) | inputs/project-docs/ |
| 2 | User Stories (userstory.md) | inputs/project-docs/ |
| 3 | PID Test Plan Template | inputs/company-template/ |

---

## Abbreviations

| Abbreviation | Description |
|--------------|-------------|
| API | Application Programming Interface |
| BDD | Behavior-Driven Development |
| CAPTCHA | Completely Automated Public Turing test to tell Computers and Humans Apart |
| CI/CD | Continuous Integration / Continuous Delivery |
| CRUD | Create, Read, Update, Delete |
| CSV | Comma-Separated Values |
| EPAM DIAL | EPAM Distributed Intelligent Abstraction Layer |
| FRD | Functional Requirements Document |
| HTTP | HyperText Transfer Protocol |
| JPA | Java Persistence API |
| JWT | JSON Web Token |
| LLM | Large Language Model |
| NIST | National Institute of Standards and Technology |
| OAuth | Open Authorization |
| OIDC | OpenID Connect |
| OWASP | Open Web Application Security Project |
| PII | Personally Identifiable Information |
| QA | Quality Assurance |
| RBAC | Role-Based Access Control |
| REST | Representational State Transfer |
| SLA | Service Level Agreement |
| TA | Travel Agent |
| UAT | User Acceptance Testing |
| UI | User Interface |
| WCAG | Web Content Accessibility Guidelines |

---

## 1. Introduction

### 1.1 Purpose

This Test Plan document describes the testing approach, scope, resources, schedule, and activities required to validate the Travel Agency Operations System. It serves as a comprehensive guide for the QA team to execute a structured, risk-driven testing strategy ensuring the application meets all functional, performance, security, and usability requirements before release.

### 1.2 Project Overview

The Travel Agency Operations System is a full-stack web application built on a layered Spring Boot RBAC-enabled architecture, deployed in a Kubernetes-ready environment. The system supports three primary user roles (Customer, Travel Agent, Admin) and integrates AI-powered services for automated feedback moderation and business analytics.

The application covers:
- **Authentication & Profile Management** — Registration, login, CAPTCHA, OAuth2, email verification, password recovery
- **Tour Discovery** — Browsing, filtering, viewing detailed tour information
- **Booking Lifecycle** — Creating, updating, canceling bookings, document uploads, status management
- **Customer Feedback** — Submitting, updating feedback with AI-powered moderation
- **Reporting & Analytics** — Automated weekly reports, agent performance metrics, sales statistics, AI-driven analytics
- **Admin Operations** — Role management, feedback moderation, dashboard operations

### 1.3 Document Scope

This document covers testing activities for all 19 user stories (US_1 through US_17, US_AI_01, US_AI_02) across all application modules. It defines entry/exit criteria, test types, test levels, risk mitigation strategies, tooling, environment requirements, and the testing schedule.

### 1.4 Intended Audience

- QA Engineers and Automation Engineers
- Project Manager / Scrum Master
- Development Team (Backend & Frontend Engineers)
- DevOps Engineer
- Product Owner / Stakeholders

---

## 2. Scope of Work

### 2.1 Components and Functions to be Tested

| # | Module / Component | User Stories | Functions to Test |
|---|-------------------|--------------|-------------------|
| 1 | **Authentication & Profile** | US_1, US_2, US_3, US_12, US_13, US_14, US_16, US_17 | User registration with field validation; Login/logout functionality; Automatic role assignment (Customer/TA/Admin); CAPTCHA verification during registration; Social login (Google, Facebook) via OAuth2/OIDC; Password recovery with verification code; Secure email verification registration; Profile update with email change verification |
| 2 | **Tour Discovery** | US_4, US_5 | Browse available tours from main page; Filter tours by destination, duration, meal plan, guests, resort type; View detailed tour information (dates, hotel, price, reviews); Hide fully-booked tours from search results; Modify tour parameters (dates, guests, meal plan) from detail page |
| 3 | **Booking Lifecycle** | US_6, US_7, US_8 | Tour booking by Customer with form validation; Overbooking prevention (capacity enforcement); Automatic Travel Agent assignment; Document upload (passports, payment confirmations); Booking management by Travel Agent (confirm, cancel, modify); Cancellation rules (10-day deadline enforcement); Automatic status update to "Finished" on tour end date; Secure booking access (Customer + assigned TA only) |
| 4 | **Customer Feedback** | US_9, US_AI_01 | Feedback submission (star rating + optional/mandatory comment); Feedback update and visibility on tour page; AI-powered automated moderation via Azure OpenAI; Moderation results processing (Approved/Flagged/Needs Edit); Fallback to manual moderation queue; Responsible AI compliance |
| 5 | **Reporting & Analytics** | US_10, US_AI_02 | Automated weekly report generation (scheduling); Agent performance report (sales, ratings, trends); Sales statistics report; Email distribution of reports (CSV/Excel format); AI-powered business activity analysis via EPAM DIAL; Data privacy (PII masking before AI processing); Asynchronous report processing |
| 6 | **Admin Operations** | US_11, US_15 | Admin dashboard (tab-based: TA list, Admin list, Reports); Feedback moderation panel (publish/hide feedback); Role management (add, block, activate, archive users); Filter feedback by rating/category; RBAC enforcement for admin-only access; Pagination for user lists |
| 7 | **Security & Access Control** | Cross-cutting | RBAC enforcement at API level (Spring Security); Session/token management; Password complexity (NIST SP 800-63B); Brute-force and credential stuffing prevention; Rate limiting on sensitive endpoints; Secure credential storage (BCrypt/Argon2) |
| 8 | **External Integrations** | Cross-cutting | Email service integration; CAPTCHA provider integration; OAuth provider integration; Azure OpenAI moderation service; EPAM DIAL analytics engine |

### 2.2 Components and Functions NOT to be Tested

| # | Component / Function | Reason for Exclusion |
|---|---------------------|---------------------|
| 1 | Third-party OAuth provider internal logic | External service — tested via integration contract only |
| 2 | Azure OpenAI model accuracy/bias | External AI service responsibility — only integration and fallback tested |
| 3 | EPAM DIAL internal processing | External service — only API contract and response handling tested |
| 4 | CAPTCHA provider challenge generation | External service — only validation flow tested |
| 5 | Email delivery infrastructure | External service — only trigger mechanism and content validated |
| 6 | Kubernetes cluster management | Infrastructure team responsibility |
| 7 | Database engine internals | Only data integrity and query correctness verified |
| 8 | Frontend pixel-perfect rendering | Out of scope for current sprint — functional validation only |

### 2.3 Third-Party Components

| # | Component | Version/Provider | Integration Type | Testing Approach |
|---|-----------|-----------------|------------------|-----------------|
| 1 | Azure OpenAI (Moderation) | Azure OpenAI SDK | REST API | Contract testing + fallback validation |
| 2 | EPAM DIAL (Analytics) | Azure OpenAI SDK | REST API | Contract testing + timeout handling |
| 3 | OAuth Providers (Google, Facebook) | OAuth2 / OIDC | Redirect-based | Integration flow testing + error handling |
| 4 | CAPTCHA Provider | External API | Server-side verification | Validation flow + accessibility testing |
| 5 | Email Service | SMTP / External | Async trigger | Trigger validation + content verification |
| 6 | MySQL / PostgreSQL | Latest stable | JPA/Hibernate | Data integrity + migration testing |
| 7 | Spring Security | 6.x | Framework | RBAC enforcement + session testing |

---

## 3. Quality and Acceptance Criteria

### 3.1 Quality Criteria

| # | Quality Attribute | Criteria | Measurement |
|---|------------------|----------|-------------|
| 1 | **Functional Correctness** | All 19 user stories pass acceptance criteria | 100% of acceptance criteria validated |
| 2 | **Security Compliance** | NIST SP 800-63B and OWASP standards met | Zero critical/high security vulnerabilities |
| 3 | **API Reliability** | All REST endpoints return correct responses | 100% API contract coverage |
| 4 | **Data Integrity** | No data corruption or loss across operations | Zero data integrity failures |
| 5 | **Integration Stability** | External services integrate correctly with fallbacks | All integration points validated with mock/stub |
| 6 | **RBAC Enforcement** | Role-based access strictly enforced | Zero unauthorized access incidents |
| 7 | **Business Rules** | Overbooking prevention, cancellation deadlines, auto-assignment working | 100% business rule validation |
| 8 | **Accessibility** | CAPTCHA accessible (audio alternatives) | WCAG 2.1 compliance for CAPTCHA |

### 3.2 Acceptance Criteria (Exit Criteria)

| # | Criterion | Target |
|---|-----------|--------|
| 1 | All Smoke test cases passed | 100% |
| 2 | All Critical Path test cases passed | 100% |
| 3 | Extended test cases passed | ≥ 95% |
| 4 | No open Critical (S1) or Major (S2) defects | 0 open |
| 5 | All HIGH-risk areas validated | 100% coverage |
| 6 | Test automation coverage for API tests | ≥ 80% |
| 7 | Test automation coverage for UI smoke tests | ≥ 70% |
| 8 | All security test scenarios executed | 100% |
| 9 | Performance benchmarks met | Response time < 3s for 95th percentile |

---

## 4. Critical Success Factors

| # | Success Factor | Description | Owner |
|---|---------------|-------------|-------|
| 1 | **Stable Test Environment** | QA and Stage environments provisioned and configured with all services | DevOps Engineer |
| 2 | **Test Data Availability** | Pre-populated database with tours, users, bookings for all roles | QA Engineers |
| 3 | **Third-Party Service Access** | API keys, credentials, and connectivity to Azure OpenAI, EPAM DIAL, OAuth providers | DevOps / Backend Engineers |
| 4 | **Timely Defect Resolution** | Critical/Major defects resolved within sprint SLA (S1: 24h, S2: 48h) | Development Team |
| 5 | **Automation Framework Ready** | Java + TestNG + RestAssured + Selenium + Cucumber framework operational | Automation Engineer |
| 6 | **Clear Requirements** | All user stories with defined acceptance criteria available | Product Owner |
| 7 | **CI/CD Pipeline Integration** | Automated tests integrated into KubeRocketCI pipeline | DevOps Engineer |
| 8 | **Service Mocking Capability** | WireMock stubs available for all external service dependencies | QA / Automation Engineers |

---

## 5. Risk Assessment

| # | Risk Description | Probability | Impact | Severity | Mitigation Strategy |
|---|-----------------|-------------|--------|----------|-------------------|
| 1 | **Tour capacity concurrency — overbooking** | High | High | Critical | Implement dedicated concurrency tests with parallel booking requests; verify database-level locking; test with load simulation using multiple simultaneous users |
| 2 | **Automatic role assignment logic failure** | Medium | High | High | Test all permutations of email matching (TA list, Admin list, Customer default); test edge cases (case sensitivity, whitespace, special characters in email); verify RBAC reflects correct role |
| 3 | **OAuth provider dependency unreliability** | Medium | High | High | Use WireMock to simulate provider failures; test graceful degradation with clear error messages; validate fallback to standard login; test token expiration and refresh flows |
| 4 | **AI moderation service unavailability** | Medium | High | High | Test fallback to manual moderation queue when Azure OpenAI is down; validate timeout handling (configurable); test retry mechanism; ensure feedback submission doesn't block on AI failure |
| 5 | **Weekly scheduler execution reliability** | Medium | Medium | Medium | Test scheduler trigger accuracy (weekly cron); validate report generation under load; test idempotency (duplicate trigger handling); verify email delivery of reports |
| 6 | **Email verification expiry logic** | Low | Medium | Medium | Test token expiration at boundary (exactly 15/30 min); test expired token rejection; test re-send verification flow; test clock skew scenarios |
| 7 | **Report aggregation correctness** | Low | Medium | Medium | Validate report calculations against known test data; test boundary values (zero bookings, single booking, maximum bookings); verify CSV/Excel export format |
| 8 | **Test environment instability** | Medium | Medium | Medium | Maintain environment health monitoring; implement smoke test gates before full regression; maintain environment parity with production |
| 9 | **Incomplete test data** | Low | Medium | Medium | Create comprehensive test data generators; maintain seed scripts for all scenarios; implement data cleanup between test runs |
| 10 | **Security vulnerabilities in authentication** | Low | Critical | High | Execute OWASP-based security test suite; test brute-force protection; validate credential stuffing prevention; verify secure session handling |

---

## 6. Resources

### 6.1 Key Project Resources

| # | Role | Name/Count | Responsibility |
|---|------|-----------|---------------|
| 1 | QA Lead | 1 | Test planning, coordination, reviews, risk management |
| 2 | QA Engineer | 2 | Manual testing, test case design, exploratory testing |
| 3 | Automation Engineer | 1 | Framework development, automated test creation, CI integration |
| 4 | Backend Engineers | 2–3 | Development, bug fixes, unit test support |
| 5 | Frontend Engineers | 1–2 | UI development, bug fixes |
| 6 | DevOps Engineer | 1 | Environment provisioning, CI/CD pipeline, monitoring |
| 7 | Product Owner | 1 | Requirements clarification, acceptance criteria validation |

### 6.2 Test Team

| # | Team Member | Role | Primary Responsibilities |
|---|-------------|------|-------------------------|
| 1 | QA Engineer 1 | Sr. QA Engineer | API testing (RestAssured), security testing, booking lifecycle, reporting module |
| 2 | QA Engineer 2 | QA Engineer | UI testing (Selenium), authentication module, tour discovery, feedback module |
| 3 | Automation Engineer | Automation Lead | Framework architecture, BDD scenario development (Cucumber), CI/CD integration, test maintenance |

### 6.3 Test Environment

| Environment | Purpose | Configuration |
|-------------|---------|---------------|
| **Dev** | Feature validation | Local/Docker, developer database, mocked external services |
| **QA** | Integration testing | Kubernetes cluster, dedicated database, real service integrations |
| **Stage** | Production simulation | Kubernetes cluster (production-mirror), full external service connectivity |
| **Prod** | Live operations | Production cluster (smoke tests only post-deployment) |

**Environment Configuration Details:**

| Component | QA Environment | Stage Environment |
|-----------|---------------|-------------------|
| Backend | Spring Boot (latest) on Kubernetes | Spring Boot (latest) on Kubernetes |
| Database | MySQL / PostgreSQL (dedicated instance) | MySQL / PostgreSQL (production-mirror) |
| AI Services | Azure OpenAI (sandbox key) | Azure OpenAI (stage key) |
| Analytics | EPAM DIAL (test endpoint) | EPAM DIAL (stage endpoint) |
| OAuth | Google/Facebook (test app credentials) | Google/Facebook (stage app credentials) |
| CI/CD | KubeRocketCI | KubeRocketCI |
| Mocking | WireMock (external service stubs) | Disabled (real services) |

#### 6.3.1 Test Tools

| # | Tool | Purpose | Version |
|---|------|---------|---------|
| 1 | **Java** | Programming language for test automation | JDK 17+ |
| 2 | **TestNG** | Test execution framework, parallel execution, data-driven testing | 7.x |
| 3 | **Selenium WebDriver** | UI browser automation | 4.x |
| 4 | **RestAssured** | REST API testing and validation | 5.x |
| 5 | **Cucumber** | BDD framework for Gherkin-based test scenarios | 7.x |
| 6 | **Maven** | Build management and dependency resolution | 3.9+ |
| 7 | **Allure Report** | Test execution reporting with dashboards | 2.x |
| 8 | **WireMock** | External service mocking and stubbing | 3.x |
| 9 | **Docker** | Test containers for database/service isolation | Latest |
| 10 | **Testcontainers** | Programmatic Docker container management for tests | 1.19+ |
| 11 | **Git** | Version control for test code | Latest |
| 12 | **JIRA** | Bug tracking and test management | Cloud |
| 13 | **Jenkins / KubeRocketCI** | CI/CD pipeline for automated test execution | Latest |
| 14 | **Postman** | Exploratory API testing and collection sharing | Latest |
| 15 | **IntelliJ IDEA** | IDE for test development | Latest |

---

## 7. Test Documentation and Deliverables

| # | Deliverable | Description | Format | Timing |
|---|-------------|-------------|--------|--------|
| 1 | Test Plan | This document — overall testing strategy and approach | .docx / .md | Before testing begins |
| 2 | Test Cases | Detailed test cases per user story with preconditions, steps, expected results | TestNG + Cucumber .feature files | Before each sprint testing phase |
| 3 | BDD Feature Files | Gherkin scenarios for all core user stories | .feature (Cucumber) | Per sprint |
| 4 | Test Execution Reports | Allure reports showing pass/fail/skip status | HTML (Allure) | After each test run |
| 5 | Bug Reports | Defects logged with severity, steps to reproduce, evidence | JIRA tickets | During testing |
| 6 | Automation Framework | Complete test automation codebase | Java/Maven project | Maintained continuously |
| 7 | Test Data Scripts | Database seed scripts and test data generators | SQL / Java scripts | Before each test cycle |
| 8 | Traceability Matrix | Mapping of user stories → test cases → execution results | Excel / JIRA | Updated per sprint |
| 9 | Test Summary Report | Sprint-end summary of testing activities and results | .docx / Confluence | End of each sprint |
| 10 | Environment Configuration | Environment setup and teardown documentation | Wiki / README | Maintained continuously |

---

## 8. Test Strategy

### 8.1 Entry Criteria

| # | Entry Criterion | Verification Method |
|---|----------------|-------------------|
| 1 | User stories defined with complete acceptance criteria | Product Owner review |
| 2 | Code deployed to QA environment and build is stable (green) | CI/CD pipeline confirmation |
| 3 | Test environment provisioned with required services | DevOps confirmation + Smoke test pass |
| 4 | Test data seeded in database | Automated seed script execution |
| 5 | External service mocks configured (WireMock) | Automation Engineer confirmation |
| 6 | API documentation available and up-to-date | Developer confirmation |
| 7 | No blocking (S1) defects from previous sprint | JIRA dashboard review |
| 8 | Automation framework updated for current sprint scope | Automation Engineer sign-off |
| 9 | Access credentials available for all environments | DevOps confirmation |

### 8.2 Test Methods

#### 8.2.1 Manual Testing

| Method | Application Area | Description |
|--------|-----------------|-------------|
| **Exploratory Testing** | All modules | Session-based exploratory testing to discover edge cases, UI/UX issues, and integration gaps not covered by scripted tests |
| **Scenario-Based Testing** | Booking lifecycle, Feedback, Reporting | End-to-end user workflow validation following real-world user journeys |
| **Security Testing** | Authentication, RBAC | Manual verification of OWASP checklist items, privilege escalation attempts, injection testing |
| **Accessibility Testing** | CAPTCHA, Registration | WCAG 2.1 compliance verification for CAPTCHA alternatives |

#### 8.2.2 Automated Testing

| Method | Tool Stack | Application Area | Description |
|--------|-----------|-----------------|-------------|
| **API Automation** | Java + RestAssured + TestNG | All REST endpoints | Automated validation of all API contracts, response codes, payload validation, error handling |
| **UI Automation** | Java + Selenium WebDriver + TestNG | Core user flows | Automated browser testing for critical user journeys (registration, login, booking, feedback) |
| **BDD Scenarios** | Cucumber + Java | All user stories | Gherkin-based acceptance test automation linked to user story acceptance criteria |
| **Integration Testing** | RestAssured + WireMock + Testcontainers | External services | Mocked and real integration testing for AI services, OAuth, Email, CAPTCHA |
| **Data-Driven Testing** | TestNG DataProvider | Forms, Filters, Validation | Parameterized tests covering multiple data combinations for input validation |
| **Regression Suite** | Full automation stack | All modules | Nightly execution of complete regression suite via CI pipeline |

#### 8.2.3 Automation Strategy

**Framework Architecture:**
```
travel-agency-tests/
├── src/
│   ├── main/java/
│   │   ├── config/          # Configuration, environment properties
│   │   ├── api/             # API client wrappers (RestAssured)
│   │   ├── pages/           # Page Object Model (Selenium)
│   │   ├── models/          # POJO request/response models
│   │   ├── utils/           # Helpers, data generators, waiters
│   │   └── listeners/       # TestNG listeners, Allure attachments
│   └── test/
│       ├── java/
│       │   ├── api/         # API test classes (RestAssured + TestNG)
│       │   ├── ui/          # UI test classes (Selenium + TestNG)
│       │   └── steps/       # Cucumber step definitions
│       └── resources/
│           ├── features/    # Cucumber .feature files (Gherkin)
│           ├── testdata/    # Test data files (JSON, CSV)
│           └── suites/      # TestNG XML suite files
├── pom.xml                  # Maven dependencies
├── docker-compose.yml       # Test containers setup
└── allure-results/          # Allure output
```

**Key Automation Principles:**
1. **Page Object Model (POM)** for all Selenium UI tests
2. **Builder Pattern** for API request construction
3. **Data-Driven** approach using TestNG DataProvider and external data files
4. **Environment-agnostic** configuration via properties files
5. **Parallel execution** using TestNG parallel suites
6. **Retry mechanism** for flaky test handling (max 2 retries)
7. **Screenshot on failure** for UI tests (attached to Allure report)
8. **API response logging** for debugging (attached to Allure report)

### 8.3 Test Types

| # | Test Type | Objective | Tools | Scope |
|---|-----------|-----------|-------|-------|
| 1 | **Functional Testing** | Verify each feature works as per acceptance criteria | RestAssured, Selenium, Cucumber | All 19 user stories |
| 2 | **Integration Testing** | Verify module interactions and external service integration | RestAssured, WireMock, Testcontainers | API layer, external services, database |
| 3 | **Security Testing** | Validate RBAC, authentication, data protection | RestAssured, Manual OWASP checks | Authentication, authorization, data handling |
| 4 | **Regression Testing** | Ensure new changes don't break existing functionality | Full automation suite (TestNG) | All modules — nightly execution |
| 5 | **Smoke Testing** | Quick validation of critical paths after deployment | TestNG smoke suite | Login, Tour browse, Book, Core API health |
| 6 | **API Contract Testing** | Validate REST API request/response contracts | RestAssured, JSON Schema validation | All 20+ REST endpoints |
| 7 | **Database Testing** | Verify data integrity, constraints, migrations | Testcontainers, SQL assertions | Users, Tours, Bookings, Feedback, Reports tables |
| 8 | **Usability Testing** | Validate user workflows are intuitive and accessible | Manual exploratory | Registration, Booking flow, CAPTCHA |
| 9 | **Compatibility Testing** | Verify cross-browser functionality | Selenium Grid / Docker browsers | Chrome, Firefox, Safari (latest 2 versions) |
| 10 | **Performance Testing** | Validate response times and concurrent load handling | JMeter / Gatling (stretch goal) | Booking concurrency, Tour search, Report generation |

### 8.4 Test Levels

#### 8.4.1 Smoke Test

**Objective:** Verify the build is stable and core functionality works. Execute after every deployment to QA/Stage.

**Execution:** Automated via CI pipeline — blocking gate for further testing.

| # | Smoke Test Scenario | Module | Priority |
|---|-------------------|--------|----------|
| 1 | Application health endpoint responds 200 | Infrastructure | P0 |
| 2 | User can register with valid data | Authentication | P0 |
| 3 | User can login with valid credentials | Authentication | P0 |
| 4 | Tour listing page loads with data | Tour Discovery | P0 |
| 5 | User can create a booking | Booking | P0 |
| 6 | User can submit feedback | Feedback | P0 |
| 7 | Admin dashboard loads | Admin | P0 |
| 8 | API authentication (token generation) works | Security | P0 |
| 9 | Database connectivity verified | Infrastructure | P0 |
| 10 | External service health checks pass | Integration | P0 |

**Duration:** ~5 minutes automated  
**Trigger:** Every deployment to QA/Stage environment

#### 8.4.2 Critical Path Test

**Objective:** Validate all primary user workflows end-to-end. Execute after successful Smoke test.

| # | Critical Path Scenario | User Role | Flow |
|---|----------------------|-----------|------|
| 1 | **Customer Registration + Login** | Customer | Register → CAPTCHA validate → Email verify → Login → Verify role = Customer |
| 2 | **Tour Discovery + Booking** | Customer | Login → Browse tours → Filter → View details → Book tour → Verify confirmation |
| 3 | **Document Upload + Agent Confirmation** | Customer + TA | Customer uploads docs → TA views → TA confirms → Status = Confirmed |
| 4 | **Booking Cancellation (within deadline)** | Customer | Login → View booking → Cancel (>10 days before) → Verify cancellation |
| 5 | **Booking Cancellation (after deadline)** | Customer | Login → View booking → Cancel (<10 days before) → Verify fee enforcement |
| 6 | **Feedback Submission + AI Moderation** | Customer | Submit feedback (stars + comment) → AI moderation → Approved → Visible on tour page |
| 7 | **Feedback Flagged by AI** | Customer | Submit inappropriate feedback → AI flags → Feedback hidden → User notified |
| 8 | **Travel Agent Booking Management** | TA | Login → View assigned bookings → Verify docs → Confirm booking → Verify no further edits |
| 9 | **Admin Role Management** | Admin | Login → Open dashboard → Add TA email → New user registers with that email → Verify TA role assigned |
| 10 | **Admin Feedback Moderation** | Admin | Login → Open moderation panel → Filter by rating → Hide feedback → Verify removed from tour page |
| 11 | **Automated Report Generation** | System | Trigger scheduler → Verify report generated → Verify email sent → Verify CSV format |
| 12 | **AI Analytics** | Admin | Upload report → Send to EPAM DIAL → Receive insights → Verify actionable summary |
| 13 | **OAuth Social Login** | Customer | Click "Login with Google" → Authenticate → Auto-link account → Verify logged in |
| 14 | **Password Recovery** | Customer | Click "Forgot Password" → Enter email → Receive code → Reset password → Login with new password |
| 15 | **RBAC Enforcement** | All | Customer attempts admin endpoint → 403 Forbidden; TA attempts admin endpoint → 403 Forbidden |

**Duration:** ~45 minutes automated, ~2 hours with manual validation  
**Trigger:** After Smoke pass, daily in CI pipeline

#### 8.4.3 Extended Test

**Objective:** Comprehensive coverage including edge cases, negative scenarios, boundary conditions, and non-functional validation.

| # | Extended Test Area | Test Scenarios |
|---|-------------------|----------------|
| 1 | **Registration Edge Cases** | Duplicate email; Invalid email format; Weak password; Empty fields; SQL injection in fields; XSS in name fields; Maximum length inputs |
| 2 | **Login Negative Cases** | Wrong password (5 attempts → lockout); Non-existent user; Expired session; Concurrent logins; CAPTCHA failure |
| 3 | **Tour Filtering Boundary** | No results found; Single result; Maximum results; Filter combinations; Empty filter submission |
| 4 | **Booking Concurrency** | 2+ users booking last slot simultaneously; Verify only one succeeds (overbooking prevention); Race condition testing |
| 5 | **Document Upload Edge Cases** | Oversized file; Invalid format; Multiple uploads; Missing mandatory documents; Corrupt file handling |
| 6 | **Feedback Validation** | 1-star without comment (should fail); 5-star without comment (should pass); Maximum comment length; Special characters; Emoji handling |
| 7 | **AI Service Failures** | Timeout simulation; Service unavailable; Malformed response; Verify manual moderation fallback activates |
| 8 | **Scheduler Edge Cases** | Scheduler fires twice (idempotency); Scheduler during heavy load; Report for zero data; Report for maximum data |
| 9 | **Security Deep Dive** | JWT token manipulation; Role escalation attempts; Expired token reuse; CSRF protection; Header injection; Parameter tampering |
| 10 | **Data Integrity** | Booking status transitions (valid/invalid); Cascade delete behavior; Foreign key constraints; Transaction rollback on failure |
| 11 | **OAuth Error Handling** | Provider timeout; Invalid token; Revoked consent; No email from provider; Email mismatch with existing account |
| 12 | **Profile Update** | Email change (verification required); Password change (current password required); Rate limiting on updates; Atomic email update |
| 13 | **Admin Dashboard** | Pagination with 100+ users; Concurrent admin operations; Archive/Block state transitions; Show/hide archived toggle |
| 14 | **Report Accuracy** | Verify calculations against known test data; Cross-reference agent performance with booking data; Revenue calculations |

**Duration:** ~4–6 hours automated + manual exploratory sessions  
**Trigger:** Nightly regression, pre-release

### 8.5 Bug and Documentation Tracking

**Bug Tracking Tool:** JIRA  
**Process:**
1. Defect discovered during testing (automated or manual)
2. QA Engineer logs bug in JIRA with mandatory fields
3. Bug triaged by QA Lead (within 4 hours)
4. Assigned to developer based on module ownership
5. Developer fixes and moves to "Ready for Retest"
6. QA Engineer retests and closes or reopens

**Bug Report Template:**

| Field | Description |
|-------|-------------|
| Title | Concise description of the defect |
| Severity | S1 / S2 / S3 / S4 (see definitions below) |
| Priority | P1 / P2 / P3 |
| Environment | Dev / QA / Stage / Prod |
| Module | Authentication / Tours / Booking / Feedback / Reporting / Admin |
| User Story | Related US number |
| Steps to Reproduce | Numbered steps to reproduce |
| Expected Result | What should happen |
| Actual Result | What actually happened |
| Evidence | Screenshots, API response logs, Allure report link |
| Assignee | Developer / Team |

#### 8.5.1 Bug Severity Definitions

| Severity | Name | Definition | Resolution SLA | Examples |
|----------|------|-----------|----------------|----------|
| **S1** | Critical / Blocker | System crash, data loss, security breach, core functionality completely broken | 24 hours | Application won't start; Overbooking occurs; Unauthorized access to admin; Data corruption in database |
| **S2** | Major | Core feature broken but workaround exists; significant functionality loss | 48 hours | Cannot complete booking flow; AI moderation fails without fallback; Reports contain wrong calculations; RBAC bypass on specific endpoint |
| **S3** | Medium | Feature works but with noticeable defects; non-critical functionality affected | Next sprint | Filter returns wrong count; Email template formatting broken; Profile photo upload fails; Pagination displays incorrectly |
| **S4** | Minor / Cosmetic | Minor visual defect, typo, or enhancement; no functional impact | Backlog | Tooltip text typo; Alignment issue on one browser; Console warning in logs; Minor UI spacing |

---

## 9. Testing Schedule

| # | Phase | Activities | Start | End | Dependencies |
|---|-------|-----------|-------|-----|--------------|
| 1 | **Test Planning** | Test plan creation, framework setup, environment provisioning | Sprint Start | Sprint Day 2 | Requirements finalized |
| 2 | **Test Design** | Test case writing, BDD scenario creation, test data preparation | Sprint Day 2 | Sprint Day 4 | Test plan approved |
| 3 | **Environment Setup** | QA environment deployment, mock service configuration, data seeding | Sprint Day 2 | Sprint Day 3 | DevOps availability |
| 4 | **Smoke Testing** | Deploy → Smoke suite execution → Go/No-Go for further testing | Every Deployment | + 30 min | Successful build |
| 5 | **Functional Testing (API)** | API test automation execution, contract validation | Sprint Day 4 | Sprint Day 7 | Build deployed to QA |
| 6 | **Functional Testing (UI)** | UI automation + manual testing of all user flows | Sprint Day 5 | Sprint Day 8 | Build deployed to QA |
| 7 | **Integration Testing** | External service integration validation, AI service testing | Sprint Day 6 | Sprint Day 8 | External services accessible |
| 8 | **Security Testing** | OWASP checklist, RBAC validation, penetration testing | Sprint Day 7 | Sprint Day 9 | Feature-complete build |
| 9 | **Regression Testing** | Full regression suite (nightly automated) | Nightly | Nightly | Automation suite updated |
| 10 | **Bug Fix Verification** | Retest resolved defects, close or reopen | Ongoing | Sprint End | Developer fix delivery |
| 11 | **UAT Support** | Support stakeholder acceptance testing if required | Sprint Day 9 | Sprint Day 10 | All S1/S2 bugs fixed |
| 12 | **Test Reporting** | Test summary, metrics, release readiness assessment | Sprint Day 10 | Sprint End | All testing complete |

**Sprint Cadence:** 2-week sprints  
**Nightly Regression:** Automated full suite — results reviewed each morning  
**Smoke Tests:** On every deployment (automated, pipeline-blocking)

---

## Appendix A: User Story to Test Coverage Mapping

| User Story | Module | Smoke | Critical Path | Extended | Automation |
|------------|--------|-------|---------------|----------|------------|
| US_1 Registration | Auth | ✓ | ✓ | ✓ | API + UI |
| US_2 Login | Auth | ✓ | ✓ | ✓ | API + UI |
| US_3 Role Assignment | Auth | — | ✓ | ✓ | API |
| US_4 Select Tours | Tours | ✓ | ✓ | ✓ | API + UI |
| US_5 View Tour Details | Tours | — | ✓ | ✓ | API + UI |
| US_6 Tour Booking | Booking | ✓ | ✓ | ✓ | API + UI |
| US_7 Document Upload | Booking | — | ✓ | ✓ | API |
| US_8 TA Booking Mgmt | Booking | — | ✓ | ✓ | API |
| US_9 Feedback | Feedback | ✓ | ✓ | ✓ | API + UI |
| US_10 Automated Reports | Reporting | — | ✓ | ✓ | API |
| US_11 Moderation Interface | Admin | — | ✓ | ✓ | API + UI |
| US_12 Update Profile | Auth | — | — | ✓ | API |
| US_13 Password Recovery | Auth | — | ✓ | ✓ | API + UI |
| US_14 CAPTCHA | Auth | ✓ | ✓ | ✓ | API |
| US_15 Admin Dashboard | Admin | ✓ | ✓ | ✓ | API + UI |
| US_16 Social Login | Auth | — | ✓ | ✓ | API |
| US_17 Secure Registration | Auth | — | ✓ | ✓ | API |
| US_AI_01 AI Moderation | Feedback | — | ✓ | ✓ | API |
| US_AI_02 AI Analytics | Reporting | — | ✓ | ✓ | API |

---

## Appendix B: Test Environment Access

| Service | QA URL | Credentials |
|---------|--------|-------------|
| Application | https://qa.travel-agency.internal | [Maintained in secrets vault] |
| Database | qa-db.travel-agency.internal:5432 | [Maintained in secrets vault] |
| WireMock | https://qa-mock.travel-agency.internal | N/A |
| Allure Reports | https://qa-reports.travel-agency.internal | Team access |
| JIRA | https://company.atlassian.net | Team accounts |
| CI/CD | KubeRocketCI dashboard | Team accounts |

---

*End of Document*
