package com.strategyplanner.testcasegenerator.service;

import com.strategyplanner.testcasegenerator.client.LlmClient;
import com.strategyplanner.testcasegenerator.config.LlmProperties;
import com.strategyplanner.testcasegenerator.model.LlmCompletionRequest;
import com.strategyplanner.testcasegenerator.model.TestCaseGenerationRequest;
import com.strategyplanner.testcasegenerator.model.TestCaseGenerationResponse;
import java.time.OffsetDateTime;
import java.util.Objects;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

@Service
public class TestCaseGenerationService {

    private final DocumentExtractionService documentExtractionService;
    private final PromptBuilderService promptBuilderService;
    private final LlmClient llmClient;
    private final LlmProperties llmProperties;

    public TestCaseGenerationService(
            DocumentExtractionService documentExtractionService,
            PromptBuilderService promptBuilderService,
            LlmClient llmClient,
            LlmProperties llmProperties
    ) {
        this.documentExtractionService = documentExtractionService;
        this.promptBuilderService = promptBuilderService;
        this.llmClient = llmClient;
        this.llmProperties = llmProperties;
    }

    public TestCaseGenerationResponse generate(MultipartFile lldFile, TestCaseGenerationRequest request) {
        String extractedText = documentExtractionService.extractText(lldFile);

        String systemPrompt = promptBuilderService.buildSystemPrompt();
        String userPrompt = promptBuilderService.buildUserPrompt(extractedText, request);

        String llmOutput = llmClient.complete(new LlmCompletionRequest(
                systemPrompt,
                userPrompt,
                Objects.requireNonNullElse(llmProperties.maxOutputTokens(), 4000),
                Objects.requireNonNullElse(llmProperties.temperature(), 0.1)
        ));

        String outputFormat = request.outputFormat() == null ? "markdown" : request.outputFormat().toLowerCase();
        return new TestCaseGenerationResponse(
                llmProperties.provider(),
                llmProperties.model(),
                lldFile.getOriginalFilename(),
                outputFormat,
                OffsetDateTime.now(),
                llmOutput
        );
    }
}
