# Test Case Generator (Spring Boot + GitHub Copilot + Claude Sonnet)

This project provides a backend API that accepts a Low Level Design (LLD) file (`.doc`, `.docx`, `.pdf`, `.md`, `.txt`, etc.), extracts content, and generates exhaustive QA test cases with deep positive/negative/edge coverage.

## Key Features
- Upload LLD in common document formats.
- Parse document text using Apache Tika.
- Generate test cases with a senior-QA prompt strategy.
- Return test output in `markdown` or `json`.
- Configured to use GitHub/Copilot-hosted model with default `claude-sonnet-4.5` (or above).

## Tech Stack
- Spring Boot 3
- Java 21
- Apache Tika
- WebClient (OpenAI-compatible chat completion endpoint)

## Configuration
Set environment variable:

- `GITHUB_MODELS_API_KEY` = your API key/token with access to model endpoint

Config defaults are in `src/main/resources/application.yml`:
- Provider: `github-copilot`
- Model: `claude-sonnet-4.5`
- Base URL: `https://models.inference.ai.azure.com`

You can switch to a higher Sonnet model by changing `app.llm.model`, for example:
- `claude-sonnet-4.7`

## Run
```bash
mvn spring-boot:run
```

Then open:
- `http://localhost:8080/` for the browser UI (upload + generate)

## API
`POST /api/test-cases/generate` (multipart/form-data)

Form parts:
- `file` (required): LLD file
- `request` (required JSON):
```json
{
  "domainContext": "Travel operations reporting platform",
  "assumptions": "Multi-tenant, RBAC enabled",
  "outputFormat": "markdown",
  "seniorityFocus": "Senior QA architect"
}
```

Example `curl`:
```bash
curl -X POST "http://localhost:8080/api/test-cases/generate" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@./sample-lld.docx" \
  -F 'request={"domainContext":"TA Operations","assumptions":"RBAC + API first","outputFormat":"markdown","seniorityFocus":"Senior QA"};type=application/json'
```

## Notes
- Output quality depends on LLD quality and detail.
- Large files are truncated using `app.parser.max-extracted-characters` to keep inference reliable.
- If your endpoint requires different auth headers, update `GithubCopilotClaudeClient`.
