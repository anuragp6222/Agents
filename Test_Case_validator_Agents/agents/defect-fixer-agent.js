/**
 * Defect Fixer Agent
 * 
 * Automatically fixes test script issues using Claude AI.
 * Features:
 * - Fix incorrect assertions
 * - Update test data
 * - Correct endpoint URLs
 */

const Anthropic = require('@anthropic-ai/sdk');
const fs = require('fs-extra');
const chalk = require('chalk');
const path = require('path');
const dayjs = require('dayjs');

class DefectFixerAgent {
    constructor(config) {
        this.config = config;
        this.client = new Anthropic();
        this.model = process.env.CLAUDE_MODEL || config.claude.model;
        this.outputDir = path.resolve(__dirname, '..', config.paths.fixedCollections);
    }

    /**
     * Fix test script issues
     */
    async fix(collectionPath, testScriptIssues) {
        console.log(chalk.blue('\n🔧 Defect Fixer Agent: Fixing test script issues...\n'));
        
        if (!testScriptIssues || testScriptIssues.length === 0) {
            console.log(chalk.green('✓ No test script issues to fix\n'));
            return { fixed: 0, fixedCollectionPath: null };
        }
        
        await fs.ensureDir(this.outputDir);
        
        // Load collection
        const collection = await fs.readJson(collectionPath);
        
        // Get fixes from Claude
        const fixes = await this.getFixesFromClaude(testScriptIssues, collection);
        
        // Apply fixes
        let fixedCount = 0;
        for (const fix of fixes) {
            if (this.applyFix(collection, fix)) {
                fixedCount++;
                console.log(chalk.green(`  ✓ Fixed: ${fix.testCaseName}`));
            }
        }
        
        // Save fixed collection
        const timestamp = dayjs().format('YYYY-MM-DD_HH-mm-ss');
        const fixedPath = path.join(
            this.outputDir,
            `fixed_collection_${timestamp}.postman_collection.json`
        );
        
        await fs.writeJson(fixedPath, collection, { spaces: 2 });
        
        console.log(chalk.green(`\n✓ Fixed ${fixedCount} issues`));
        console.log(chalk.gray(`  Saved to: ${fixedPath}\n`));
        
        return {
            fixed: fixedCount,
            fixedCollectionPath: fixedPath,
            fixes
        };
    }

    /**
     * Get fixes from Claude
     */
    async getFixesFromClaude(issues, collection) {
        const prompt = `You are an expert at fixing Postman test scripts.

## Test Script Issues to Fix:
${JSON.stringify(issues, null, 2)}

## Current Collection Variables:
${JSON.stringify(collection.variable, null, 2)}

## Task:
For each issue that is a TEST_SCRIPT_ISSUE, provide the fix.

Common fixes:
1. Update expected status code (e.g., accept 400 OR 404 for invalid IDs)
2. Update collection variables (credentials, IDs)
3. Fix assertion logic (accept multiple valid responses)

## Response Format (JSON array):
[
  {
    "testCaseName": "test name",
    "fixType": "UPDATE_ASSERTION|UPDATE_VARIABLE|UPDATE_URL",
    "originalValue": "what was wrong",
    "newValue": "the fix",
    "explanation": "why this fixes it"
  }
]

Only output the JSON array.`;

        try {
            const response = await this.client.messages.create({
                model: this.model,
                max_tokens: this.config.claude.maxTokens,
                messages: [{ role: 'user', content: prompt }]
            });
            
            const content = response.content[0].text;
            const jsonMatch = content.match(/\[[\s\S]*\]/);
            if (jsonMatch) {
                return JSON.parse(jsonMatch[0]);
            }
        } catch (error) {
            console.log(chalk.yellow(`⚠ Claude API error: ${error.message}`));
        }
        
        // Return empty if Claude fails
        return [];
    }

    /**
     * Apply a fix to the collection
     */
    applyFix(collection, fix) {
        try {
            switch (fix.fixType) {
                case 'UPDATE_VARIABLE':
                    return this.updateVariable(collection, fix);
                case 'UPDATE_ASSERTION':
                    return this.updateAssertion(collection, fix);
                case 'UPDATE_URL':
                    return this.updateUrl(collection, fix);
                default:
                    return false;
            }
        } catch (error) {
            console.log(chalk.yellow(`  ⚠ Could not apply fix: ${error.message}`));
            return false;
        }
    }

    /**
     * Update collection variable
     */
    updateVariable(collection, fix) {
        const variable = collection.variable?.find(v => v.key === fix.variableName);
        if (variable) {
            variable.value = fix.newValue;
            return true;
        }
        return false;
    }

    /**
     * Update assertion in test script
     */
    updateAssertion(collection, fix) {
        // Find the item in the collection
        const item = this.findItemByName(collection.item, fix.testCaseName);
        if (!item) return false;
        
        const testScript = item.event?.find(e => e.listen === 'test');
        if (!testScript?.script?.exec) return false;
        
        // Replace the assertion
        const exec = testScript.script.exec;
        for (let i = 0; i < exec.length; i++) {
            if (exec[i].includes(fix.originalValue)) {
                exec[i] = exec[i].replace(fix.originalValue, fix.newValue);
                return true;
            }
        }
        
        return false;
    }

    /**
     * Update URL in request
     */
    updateUrl(collection, fix) {
        const item = this.findItemByName(collection.item, fix.testCaseName);
        if (!item?.request?.url) return false;
        
        if (typeof item.request.url === 'string') {
            item.request.url = item.request.url.replace(fix.originalValue, fix.newValue);
        } else if (item.request.url.raw) {
            item.request.url.raw = item.request.url.raw.replace(fix.originalValue, fix.newValue);
        }
        
        return true;
    }

    /**
     * Find item by name (recursive)
     */
    findItemByName(items, name) {
        if (!items) return null;
        
        for (const item of items) {
            if (item.name === name) {
                return item;
            }
            if (item.item) {
                const found = this.findItemByName(item.item, name);
                if (found) return found;
            }
        }
        
        return null;
    }
}

module.exports = DefectFixerAgent;
