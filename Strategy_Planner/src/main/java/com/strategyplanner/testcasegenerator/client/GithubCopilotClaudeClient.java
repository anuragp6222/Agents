package com.strategyplanner.testcasegenerator.client;

import com.fasterxml.jackson.databind.JsonNode;
import com.strategyplanner.testcasegenerator.config.LlmProperties;
import com.strategyplanner.testcasegenerator.model.LlmCompletionRequest;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.reactive.function.client.ClientResponse;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

@Component
public class GithubCopilotClaudeClient implements LlmClient {

    private final WebClient webClient;
    private final LlmProperties llmProperties;

    public GithubCopilotClaudeClient(WebClient llmWebClient, LlmProperties llmProperties) {
        this.webClient = llmWebClient;
        this.llmProperties = llmProperties;
    }

    @Override
    public String complete(LlmCompletionRequest request) {
        if (!StringUtils.hasText(llmProperties.apiKey())) {
            throw new IllegalStateException("GITHUB_MODELS_API_KEY is not configured.");
        }

        List<String> modelCandidates = buildModelCandidates(llmProperties.model());
        LlmRequestException lastError = null;
        JsonNode response = null;

        for (String modelCandidate : modelCandidates) {
            try {
                response = callModel(modelCandidate, request);
                break;
            } catch (LlmRequestException ex) {
                lastError = ex;
                if (isUnknownModelError(ex)) {
                    continue;
                }
                throw new RuntimeException("Failed to call LLM provider: " + ex.getMessage(), ex);
            }
        }

        if (response == null && lastError != null && isUnknownModelError(lastError)) {
            List<String> discoveredModels = discoverAvailableModels();
            List<String> discoveredClaudeModels = discoveredModels.stream()
                    .filter(model -> {
                        String lower = model.toLowerCase();
                        return lower.contains("claude") || lower.contains("sonnet");
                    })
                    .sorted(Comparator.naturalOrder())
                    .toList();

            List<String> retryModels = discoveredClaudeModels.isEmpty() ? discoveredModels : discoveredClaudeModels;
            for (String discoveredModel : retryModels) {
                try {
                    response = callModel(discoveredModel, request);
                    break;
                } catch (LlmRequestException ex) {
                    lastError = ex;
                }
            }

            if (response == null) {
                String available = discoveredModels.isEmpty()
                        ? "none returned from /models"
                        : String.join(", ", discoveredModels);
                throw new RuntimeException("Failed to call LLM provider: " + lastError.getMessage()
                        + " | Available models from provider: " + available);
            }
        }

        if (response == null) {
            String baseMessage = lastError == null ? "No response from LLM provider." : lastError.getMessage();
            throw new RuntimeException("Failed to call LLM provider: " + baseMessage);
        }

        if (response == null || response.path("choices").isEmpty()) {
            throw new RuntimeException("LLM response did not contain any choices.");
        }

        JsonNode contentNode = response.path("choices").get(0).path("message").path("content");
        if (contentNode.isMissingNode() || contentNode.isNull()) {
            throw new RuntimeException("LLM response did not contain message content.");
        }
        return contentNode.asText();
    }

    private JsonNode callModel(String model, LlmCompletionRequest request) {
        Map<String, Object> payload = Map.of(
                "model", model,
                "messages", List.of(
                        Map.of("role", "system", "content", request.systemPrompt()),
                        Map.of("role", "user", "content", request.userPrompt())
                ),
                "temperature", request.temperature(),
                "max_tokens", request.maxTokens()
        );

        return webClient.post()
                .uri("/chat/completions")
                .header(HttpHeaders.AUTHORIZATION, "Bearer " + llmProperties.apiKey())
                .header("api-key", llmProperties.apiKey())
                .header(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_JSON_VALUE)
                .accept(MediaType.APPLICATION_JSON)
                .bodyValue(payload)
                .exchangeToMono(this::mapResponse)
                .timeout(Duration.ofSeconds(120))
                .block();
    }

    private boolean isUnknownModelError(LlmRequestException exception) {
        return exception.statusCode == 400
                && exception.responseBody != null
                && exception.responseBody.toLowerCase().contains("unknown_model");
    }

    private List<String> buildModelCandidates(String configuredModel) {
        LinkedHashSet<String> candidates = new LinkedHashSet<>();
        String model = StringUtils.hasText(configuredModel) ? configuredModel.trim() : "anthropic/claude-sonnet-4.5";

        candidates.add(model);

        if (model.contains(".") && !model.contains("/")) {
            candidates.add(model.replace('.', '-'));
        }
        if (model.contains("-") && !model.contains("/")) {
            candidates.add(model.replace('-', '.'));
        }
        if (!model.contains("/")) {
            candidates.add("anthropic/" + model);
            if (model.contains(".")) {
                candidates.add("anthropic/" + model.replace('.', '-'));
            }
        }

        candidates.add("anthropic/claude-sonnet-4.5");
        candidates.add("anthropic/claude-sonnet-4-5");
        candidates.add("anthropic/claude-sonnet-4");
        candidates.add("claude-sonnet-4.5");
        candidates.add("claude-sonnet-4-5");
        candidates.add("claude-sonnet-4");
        candidates.add("claude-3.7-sonnet");
        candidates.add("claude-3-7-sonnet");
        candidates.add("claude-3.5-sonnet");
        candidates.add("claude-3-5-sonnet");

        return new ArrayList<>(candidates);
    }

    private List<String> discoverAvailableModels() {
        try {
            JsonNode response = webClient.get()
                    .uri("/models")
                    .header(HttpHeaders.AUTHORIZATION, "Bearer " + llmProperties.apiKey())
                    .header("api-key", llmProperties.apiKey())
                    .accept(MediaType.APPLICATION_JSON)
                    .retrieve()
                    .bodyToMono(JsonNode.class)
                    .timeout(Duration.ofSeconds(30))
                    .block();

            if (response == null) {
                return List.of();
            }

            JsonNode data = response.path("data");
            if (!data.isArray()) {
                return List.of();
            }

            List<String> ids = new ArrayList<>();
            for (JsonNode model : data) {
                String id = model.path("id").asText(null);
                if (StringUtils.hasText(id)) {
                    ids.add(id);
                }
            }
            return ids.stream().distinct().collect(Collectors.toList());
        } catch (Exception ex) {
            return List.of();
        }
    }

    private Mono<JsonNode> mapResponse(ClientResponse response) {
        if (response.statusCode().is2xxSuccessful()) {
            return response.bodyToMono(JsonNode.class);
        }

        return response.bodyToMono(String.class)
                .defaultIfEmpty("No response body")
                .flatMap(body -> Mono.error(new LlmRequestException(
                        response.statusCode().value(),
                        body,
                        "HTTP " + response.statusCode().value() + " from LLM provider. Response: " + body +
                                " | Check app.llm.model and prompt size or access permissions."
                )));
    }

    private static final class LlmRequestException extends RuntimeException {
        private final int statusCode;
        private final String responseBody;

        private LlmRequestException(int statusCode, String responseBody, String message) {
            super(message);
            this.statusCode = statusCode;
            this.responseBody = responseBody;
        }
    }
}
