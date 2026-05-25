package com.strategyplanner.testcasegenerator.service;

import com.strategyplanner.testcasegenerator.config.ParserProperties;
import java.io.IOException;
import java.io.InputStream;
import java.util.Objects;
import org.apache.tika.exception.TikaException;
import org.apache.tika.Tika;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

@Service
public class DocumentExtractionService {

    private final Tika tika;
    private final ParserProperties parserProperties;

    public DocumentExtractionService(ParserProperties parserProperties) {
        this.tika = new Tika();
        this.parserProperties = parserProperties;
    }

    public String extractText(MultipartFile file) {
        validateFile(file);

        try (InputStream inputStream = file.getInputStream()) {
            String extracted = tika.parseToString(inputStream);
            if (extracted == null || extracted.isBlank()) {
                throw new IllegalArgumentException("Uploaded file does not contain readable text.");
            }
            int maxChars = Objects.requireNonNullElse(parserProperties.maxExtractedCharacters(), 120000);
            return extracted.length() > maxChars ? extracted.substring(0, maxChars) : extracted;
        } catch (IOException | TikaException e) {
            throw new RuntimeException("Failed to parse uploaded document.", e);
        }
    }

    private static void validateFile(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new IllegalArgumentException("LLD document file is required.");
        }
        String originalFileName = file.getOriginalFilename();
        if (originalFileName == null || originalFileName.isBlank()) {
            throw new IllegalArgumentException("Uploaded file name is missing.");
        }
    }
}
