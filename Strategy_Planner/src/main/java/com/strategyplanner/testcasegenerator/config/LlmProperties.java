package com.strategyplanner.testcasegenerator.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "app.llm")
public record LlmProperties(
        String provider,
        String model,
        String baseUrl,
        String apiKey,
        Integer maxOutputTokens,
        Double temperature
) {
}
