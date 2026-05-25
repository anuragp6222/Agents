package com.strategyplanner.testcasegenerator.model;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

public record TestCaseGenerationRequest(
        String domainContext,
        String assumptions,
        @Pattern(regexp = "(?i)markdown|json", message = "outputFormat must be markdown or json")
        String outputFormat,
        @NotBlank(message = "seniorityFocus is required")
        String seniorityFocus
) {
}
