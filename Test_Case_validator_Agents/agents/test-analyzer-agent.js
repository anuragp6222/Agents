/**
 * Test Analyzer Agent
 * 
 * Uses Claude AI to analyze test failures and categorize them.
 * Features:
 * - Analyze test results
 * - Categorize failures (test script issue vs developer bug)
 * - Suggest fixes
 */

const Anthropic = require('@anthropic-ai/sdk');
const fs = require('fs-extra');
const chalk = require('chalk');
const path = require('path');

class TestAnalyzerAgent {
    constructor(config) {
        this.config = config;
        this.client = new Anthropic();
        this.model = process.env.CLAUDE_MODEL || config.claude.model;
    }

    /**
     * Analyze test results
     */
    async analyze(runResults, apiSpecPath) {
        console.log(chalk.blue('\n🔍 Test Analyzer Agent: Analyzing failures...\n'));
        
        // Load API spec if available
        let apiSpec = null;
        if (apiSpecPath && await fs.pathExists(apiSpecPath)) {
            apiSpec = await fs.readJson(apiSpecPath);
        }
        
        // Parse JSON results
        const jsonResults = runResults.parsedResults;
        if (!jsonResults) {
            throw new Error('No JSON results to analyze');
        }
        
        // Extract failures
        const failures = this.extractFailures(jsonResults);
        console.log(chalk.yellow(`Found ${failures.length} failed assertions to analyze\n`));
        
        if (failures.length === 0) {
            return {
                totalTests: jsonResults.run?.stats?.assertions?.total || 0,
                passed: jsonResults.run?.stats?.assertions?.total || 0,
                failed: 0,
                testScriptIssues: [],
                developerBugs: []
            };
        }
        
        // Use Claude to analyze each failure
        const analysis = await this.analyzeWithClaude(failures, apiSpec);
        
        // Categorize results
        const testScriptIssues = analysis.filter(a => a.category === 'TEST_SCRIPT_ISSUE');
        const developerBugs = analysis.filter(a => a.category !== 'TEST_SCRIPT_ISSUE');
        
        console.log(chalk.green(`✓ Analysis complete:`));
        console.log(chalk.gray(`  Test Script Issues: ${testScriptIssues.length}`));
        console.log(chalk.gray(`  Developer Bugs: ${developerBugs.length}\n`));
        
        return {
            totalTests: jsonResults.run?.stats?.assertions?.total || 0,
            passed: (jsonResults.run?.stats?.assertions?.total || 0) - failures.length,
            failed: failures.length,
            testScriptIssues,
            developerBugs,
            rawAnalysis: analysis
        };
    }

    /**
     * Extract failures from Newman JSON results
     */
    extractFailures(jsonResults) {
        const failures = [];
        
        if (!jsonResults.run?.executions) {
            return failures;
        }
        
        jsonResults.run.executions.forEach(execution => {
            const itemName = execution.item.name;
            const request = execution.request;
            const response = execution.response;
            
            // Get folder name for context
            let folderPath = '';
            if (execution.item._postman_id) {
                // Try to get parent folder from the collection structure
                folderPath = itemName;
            }
            
            execution.assertions?.forEach(assertion => {
                if (assertion.error) {
                    failures.push({
                        testCaseId: this.extractTestCaseId(itemName),
                        testCaseName: itemName,
                        folderPath: folderPath,
                        assertionName: assertion.assertion,
                        errorMessage: assertion.error.message,
                        endpoint: request ? `${request.method} ${this.formatUrl(request.url)}` : 'Unknown',
                        method: request?.method || 'Unknown',
                        url: request ? this.formatUrl(request.url) : 'Unknown',
                        expectedStatus: this.extractExpectedStatus(assertion.error.message),
                        actualStatus: response?.code,
                        actualStatusText: response?.status,
                        responseBody: response?.body ? this.truncateBody(response.stream?.toString()) : null
                    });
                }
            });
        });
        
        return failures;
    }

    /**
     * Extract test case ID from name
     */
    extractTestCaseId(name) {
        const match = name.match(/TC_US\d+_\d+/);
        return match ? match[0] : null;
    }

    /**
     * Format URL for display
     */
    formatUrl(url) {
        if (typeof url === 'string') return url;
        if (url.raw) return url.raw;
        if (url.host && url.path) {
            const host = Array.isArray(url.host) ? url.host.join('.') : url.host;
            const path = Array.isArray(url.path) ? url.path.join('/') : url.path;
            return `${host}/${path}`;
        }
        return 'Unknown';
    }

    /**
     * Extract expected status from error message
     */
    extractExpectedStatus(message) {
        const match = message.match(/expected.*status.*?(\d{3})/i);
        return match ? parseInt(match[1]) : null;
    }

    /**
     * Truncate response body
     */
    truncateBody(body, maxLength = 500) {
        if (!body) return null;
        if (body.length <= maxLength) return body;
        return body.substring(0, maxLength) + '...';
    }

    /**
     * Use Claude to analyze failures
     */
    async analyzeWithClaude(failures, apiSpec) {
        const prompt = this.buildAnalysisPrompt(failures, apiSpec);
        
        try {
            const response = await this.client.messages.create({
                model: this.model,
                max_tokens: this.config.claude.maxTokens,
                messages: [
                    {
                        role: 'user',
                        content: prompt
                    }
                ]
            });
            
            const content = response.content[0].text;
            return this.parseClaudeResponse(content, failures);
            
        } catch (error) {
            console.log(chalk.yellow(`⚠ Claude API error: ${error.message}`));
            console.log(chalk.yellow('  Falling back to rule-based analysis...\n'));
            return this.ruleBasedAnalysis(failures, apiSpec);
        }
    }

    /**
     * Build prompt for Claude analysis
     */
    buildAnalysisPrompt(failures, apiSpec) {
        const apiSpecSummary = apiSpec ? this.summarizeApiSpec(apiSpec) : 'No API specification provided';
        
        return `You are an expert QA analyst. Analyze the following API test failures and categorize each one.

## API Specification Summary:
${apiSpecSummary}

## Test Failures:
${JSON.stringify(failures, null, 2)}

## Task:
For each failure, determine if it's:
1. **TEST_SCRIPT_ISSUE** - The test assertion is incorrect (wrong expected value, wrong endpoint, wrong credentials, etc.)
2. **SERVER_ERROR_500** - Server returns 500 instead of proper validation error (400)
3. **INVALID_ENUM_ACCEPTED** - Invalid enum values accepted when they should be rejected
4. **MISSING_VALIDATION** - Input validation is missing or incomplete
5. **AUTH_ERROR** - Authentication/Authorization issue in the API
6. **DATA_CONFLICT** - Test data conflict (409 Conflict)
7. **CONTRACT_MISMATCH** - Response doesn't match API contract

## Response Format:
Respond with a JSON array where each object has:
{
  "testCaseId": "TC_US4_xxx",
  "testCaseName": "...",
  "category": "CATEGORY_NAME",
  "severity": "HIGH|MEDIUM|LOW",
  "analysis": "Brief explanation",
  "recommendation": "What should be done to fix this",
  "isTestScriptIssue": true/false
}

Only output the JSON array, no other text.`;
    }

    /**
     * Summarize API spec for prompt
     */
    summarizeApiSpec(apiSpec) {
        if (!apiSpec.paths) return 'Invalid API specification';
        
        const summary = [];
        
        for (const [path, methods] of Object.entries(apiSpec.paths)) {
            for (const [method, details] of Object.entries(methods)) {
                if (['get', 'post', 'put', 'delete', 'patch'].includes(method)) {
                    const params = details.parameters?.map(p => `${p.name}(${p.schema?.type || 'any'})`).join(', ') || 'none';
                    summary.push(`${method.toUpperCase()} ${path} - params: ${params}`);
                }
            }
        }
        
        return summary.join('\n');
    }

    /**
     * Parse Claude response
     */
    parseClaudeResponse(content, originalFailures) {
        try {
            // Try to extract JSON from response
            const jsonMatch = content.match(/\[[\s\S]*\]/);
            if (jsonMatch) {
                const parsed = JSON.parse(jsonMatch[0]);
                return parsed.map((item, index) => ({
                    ...originalFailures[index],
                    ...item
                }));
            }
        } catch (error) {
            console.log(chalk.yellow('⚠ Could not parse Claude response, using rule-based analysis'));
        }
        
        return this.ruleBasedAnalysis(originalFailures);
    }

    /**
     * Rule-based analysis fallback
     */
    ruleBasedAnalysis(failures, apiSpec = null) {
        return failures.map(failure => {
            let category = 'UNKNOWN';
            let severity = 'MEDIUM';
            let analysis = '';
            let recommendation = '';
            let isTestScriptIssue = false;
            
            const expected = failure.expectedStatus;
            const actual = failure.actualStatus;
            const error = failure.errorMessage.toLowerCase();
            
            // Server Error (500 instead of 400)
            if (actual === 500 && (expected === 400 || expected === 404)) {
                category = 'SERVER_ERROR_500';
                severity = 'HIGH';
                analysis = 'Server crashes with 500 error instead of returning proper validation error';
                recommendation = 'Add input validation to return 400 Bad Request for invalid parameters';
            }
            // Invalid enum accepted
            else if (actual === 200 && expected === 400 && (error.includes('enum') || error.includes('invalid'))) {
                category = 'INVALID_ENUM_ACCEPTED';
                severity = 'MEDIUM';
                analysis = 'API accepts invalid enum values without validation';
                recommendation = 'Add enum validation to reject invalid values with 400 Bad Request';
            }
            // Auth errors
            else if (actual === 401 || actual === 403 || actual === 423) {
                category = 'AUTH_ERROR';
                severity = 'HIGH';
                analysis = 'Authentication or authorization issue';
                recommendation = 'Check user credentials, token, or account status';
            }
            // Data conflict
            else if (actual === 409) {
                category = 'DATA_CONFLICT';
                severity = 'MEDIUM';
                analysis = 'Duplicate data conflict in database';
                recommendation = 'Use unique test data or clean up database before tests';
            }
            // Whitespace/empty validation
            else if (actual === 200 && expected === 400 && (error.includes('whitespace') || error.includes('empty'))) {
                category = 'MISSING_VALIDATION';
                severity = 'MEDIUM';
                analysis = 'Input validation missing for whitespace or empty values';
                recommendation = 'Add input trimming and validation';
            }
            // Default
            else {
                category = 'CONTRACT_MISMATCH';
                severity = 'LOW';
                analysis = `Expected ${expected}, got ${actual}`;
                recommendation = 'Review API behavior against specification';
            }
            
            return {
                ...failure,
                category,
                severity,
                analysis,
                recommendation,
                isTestScriptIssue
            };
        });
    }
}

module.exports = TestAnalyzerAgent;
