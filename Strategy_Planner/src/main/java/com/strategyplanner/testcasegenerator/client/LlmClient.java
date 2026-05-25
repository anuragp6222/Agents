package com.strategyplanner.testcasegenerator.client;

import com.strategyplanner.testcasegenerator.model.LlmCompletionRequest;

public interface LlmClient {
    String complete(LlmCompletionRequest request);
}
