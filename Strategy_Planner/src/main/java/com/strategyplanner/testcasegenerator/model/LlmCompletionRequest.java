package com.strategyplanner.testcasegenerator.model;

public record LlmCompletionRequest(
        String systemPrompt,
        String userPrompt,
        int maxTokens,
        double temperature
) {
}
