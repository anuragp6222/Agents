package com.strategyplanner.testcasegenerator.model;

import java.time.OffsetDateTime;

public record TestCaseGenerationResponse(
        String provider,
        String model,
        String sourceFileName,
        String outputFormat,
        OffsetDateTime generatedAt,
        String generatedTestCases
) {
}
