package com.strategyplanner.testcasegenerator.service;

import com.strategyplanner.testcasegenerator.model.TestCaseGenerationRequest;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

@Service
public class PromptBuilderService {

    private static final int MAX_LLD_CONTENT_IN_PROMPT = 24000;

    public String buildSystemPrompt() {
        return """
                You are a Principal QA Architect.
                Generate exhaustive, production-ready test cases from a Low Level Design document.
                Include functional, integration, data, validation, security, resiliency, observability, performance, compatibility, accessibility, and operations coverage.
                Always include happy paths, negative paths, boundary values, equivalence classes, invalid format checks, null/missing data checks, race/concurrency tests, and failure injection scenarios.
                Include API contract checks, database validations, authorization matrix tests, and deployment/configuration validation where applicable.

                Output quality requirements:
                1) No generic placeholders.
                2) Every test case has: ID, title, priority, risk, preconditions, test data, steps, expected result, and automation candidates.
                3) Add traceability mapping from requirement/design section to test case IDs.
                4) Add separate section for edge cases and a separate section for non-functional tests.
                5) Add a defect prevention checklist and assumptions list.
                6) If information is missing, explicitly list assumptions and open questions.
                """;
    }

    public String buildUserPrompt(String extractedDocumentText, TestCaseGenerationRequest request) {
        String outputFormat = "markdown";
        String promptReadyLld = fitForPrompt(extractedDocumentText);

        return """
                Analyze the uploaded LLD content and generate complete test coverage from a senior QA perspective.

                Requested output format: %s
                Seniority focus: %s
                Domain context: %s
                Additional assumptions from user: %s

                LLD Content:
                ---START OF LLD---
                %s
                ---END OF LLD---

                Expected Output Structure:
                1. Scope Summary
                2. Requirement/Component Inventory
                3. Test Scenario Matrix (valid, invalid, edge, security, performance)
                4. Detailed Test Cases (deep coverage)
                5. High-Level Test Suites (smoke, sanity, regression, E2E)
                6. API and Integration Test Cases
                7. Data Validation and DB Test Cases
                8. Risk-based Prioritization and Coverage Gaps
                9. Traceability Table (LLD section -> test case IDs)
                10. Automation Recommendations (Spring Boot + JUnit/TestNG + RestAssured + Selenium/Playwright options)
                11. Open Questions / Missing Clarifications

                                Formatting rules (mandatory):
                                - Use Markdown only.
                                - Present section 3, 4, 6, 7, and 9 as Markdown tables.
                                - Detailed test cases must be in a table with columns:
                                    | Test Case ID | Title | Category | Priority | Risk | Preconditions | Test Data | Steps | Expected Result | Automation Layer | Tags |
                                - Do not return JSON.
                """.formatted(
                outputFormat,
                request.seniorityFocus(),
                safe(request.domainContext()),
                safe(request.assumptions()),
                promptReadyLld
        );
    }

    private String safe(String value) {
        return StringUtils.hasText(value) ? value : "N/A";
    }

    private String fitForPrompt(String extractedDocumentText) {
        if (!StringUtils.hasText(extractedDocumentText)) {
            return "No readable LLD text extracted.";
        }

        if (extractedDocumentText.length() <= MAX_LLD_CONTENT_IN_PROMPT) {
            return extractedDocumentText;
        }

        return extractedDocumentText.substring(0, MAX_LLD_CONTENT_IN_PROMPT)
                + "\n\n[TRUNCATED] LLD content was truncated to fit model context window.";
    }
}
