package com.strategyplanner.testcasegenerator.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "app.parser")
public record ParserProperties(
        Integer maxExtractedCharacters
) {
}
