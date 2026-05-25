package com.strategyplanner.testcasegenerator.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.reactive.function.client.WebClient;

@Configuration
@EnableConfigurationProperties({LlmProperties.class, ParserProperties.class})
public class AppConfig {

    @Bean
    public WebClient llmWebClient(LlmProperties llmProperties) {
        return WebClient.builder()
                .baseUrl(llmProperties.baseUrl())
                .build();
    }
}
