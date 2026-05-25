package com.strategyplanner.testcasegenerator.controller;

import com.strategyplanner.testcasegenerator.model.TestCaseGenerationRequest;
import com.strategyplanner.testcasegenerator.model.TestCaseGenerationResponse;
import com.strategyplanner.testcasegenerator.service.TestCaseGenerationService;
import jakarta.validation.Valid;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/test-cases")
@Validated
public class TestCaseGenerationController {

    private final TestCaseGenerationService testCaseGenerationService;

    public TestCaseGenerationController(TestCaseGenerationService testCaseGenerationService) {
        this.testCaseGenerationService = testCaseGenerationService;
    }

    @GetMapping("/generate")
    public ResponseEntity<Map<String, String>> generateHelp() {
        return ResponseEntity.status(HttpStatus.METHOD_NOT_ALLOWED).body(Map.of(
                "error", "Method not allowed",
                "message", "Use POST /api/test-cases/generate with multipart/form-data parts: file and request",
                "exampleRequestJson", "{\"domainContext\":\"Travel operations\",\"assumptions\":\"RBAC\",\"outputFormat\":\"markdown\",\"seniorityFocus\":\"Senior QA architect\"}"
        ));
    }

    @PostMapping(value = "/generate", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<TestCaseGenerationResponse> generate(
            @RequestPart("file") MultipartFile file,
            @Valid @RequestPart("request") TestCaseGenerationRequest request
    ) {
        return ResponseEntity.ok(testCaseGenerationService.generate(file, request));
    }
}
