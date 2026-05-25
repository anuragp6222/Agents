/**
 * Collection Runner Agent
 * 
 * Responsible for running Postman collections using Newman.
 * Features:
 * - Execute collections with various reporters
 * - Capture test results
 * - Generate reports
 */

const { exec } = require('child_process');
const path = require('path');
const fs = require('fs-extra');
const chalk = require('chalk');
const dayjs = require('dayjs');

class CollectionRunnerAgent {
    constructor(config) {
        this.config = config;
        this.outputDir = path.resolve(__dirname, '..', config.paths.output);
        this.reportsDir = path.resolve(__dirname, '..', config.paths.reports);
        this.allureResults = path.resolve(__dirname, '..', config.paths.allureResults);
    }

    /**
     * Run Newman collection
     */
    async run(collectionPath, environmentPath) {
        console.log(chalk.blue('\n🏃 Collection Runner Agent: Executing tests...\n'));
        
        await fs.ensureDir(this.reportsDir);
        await fs.ensureDir(this.allureResults);
        
        const timestamp = dayjs().format('YYYY-MM-DD_HH-mm-ss');
        const htmlReportPath = path.join(this.reportsDir, `test_report_${timestamp}.html`);
        const jsonReportPath = path.join(this.reportsDir, `test_results_${timestamp}.json`);
        
        const command = this.buildNewmanCommand(
            collectionPath,
            environmentPath,
            htmlReportPath,
            jsonReportPath
        );
        
        console.log(chalk.gray(`Executing: ${command.substring(0, 100)}...\n`));
        
        const output = await this.executeCommand(command);
        
        // Parse JSON results
        let results = null;
        if (await fs.pathExists(jsonReportPath)) {
            results = await fs.readJson(jsonReportPath);
        }
        
        return {
            success: true,
            htmlReport: htmlReportPath,
            jsonResults: jsonReportPath,
            rawOutput: output,
            parsedResults: results,
            timestamp
        };
    }

    /**
     * Build Newman command
     */
    buildNewmanCommand(collectionPath, environmentPath, htmlReportPath, jsonReportPath) {
        let cmd = `newman run "${collectionPath}"`;
        
        if (environmentPath) {
            cmd += ` --environment "${environmentPath}"`;
        }
        
        cmd += ` --reporters cli,htmlextra,json,allure`;
        cmd += ` --reporter-htmlextra-export "${htmlReportPath}"`;
        cmd += ` --reporter-htmlextra-title "API Test Report"`;
        cmd += ` --reporter-htmlextra-showOnlyFails false`;
        cmd += ` --reporter-htmlextra-logs`;
        cmd += ` --reporter-json-export "${jsonReportPath}"`;
        cmd += ` --reporter-allure-export "${this.allureResults}"`;
        cmd += ` --delay-request ${this.config.newman.delayRequest}`;
        cmd += ` --timeout-request ${this.config.newman.timeout}`;
        
        return cmd;
    }

    /**
     * Execute shell command
     */
    executeCommand(command) {
        return new Promise((resolve, reject) => {
            exec(command, { maxBuffer: 1024 * 1024 * 10 }, (error, stdout, stderr) => {
                // Newman returns non-zero exit code when tests fail
                // We still want to capture the output
                resolve(stdout + stderr);
            });
        });
    }

    /**
     * Generate Allure report from results
     */
    async generateAllureReport() {
        console.log(chalk.blue('\n📊 Generating Allure Report...\n'));
        
        const allureReportDir = path.resolve(__dirname, '..', this.config.paths.allureReport);
        await fs.ensureDir(allureReportDir);
        
        const command = `allure generate "${this.allureResults}" --clean -o "${allureReportDir}"`;
        
        try {
            await this.executeCommand(command);
            console.log(chalk.green(`✓ Allure report generated at: ${allureReportDir}`));
            return allureReportDir;
        } catch (error) {
            console.log(chalk.yellow('⚠ Allure report generation skipped (allure-commandline may not be installed)'));
            return null;
        }
    }

    /**
     * Parse Newman JSON results
     */
    parseResults(jsonResults) {
        if (!jsonResults || !jsonResults.run) {
            return null;
        }
        
        const run = jsonResults.run;
        const stats = run.stats;
        
        const failures = [];
        
        run.executions.forEach(execution => {
            const itemName = execution.item.name;
            const request = execution.request;
            
            execution.assertions?.forEach(assertion => {
                if (assertion.error) {
                    failures.push({
                        testName: itemName,
                        assertionName: assertion.assertion,
                        error: assertion.error.message,
                        endpoint: `${request.method} ${request.url.toString()}`,
                        responseCode: execution.response?.code,
                        responseStatus: execution.response?.status
                    });
                }
            });
        });
        
        return {
            totalRequests: stats.requests.total,
            totalAssertions: stats.assertions.total,
            failedAssertions: stats.assertions.failed,
            passedAssertions: stats.assertions.total - stats.assertions.failed,
            failures
        };
    }
}

module.exports = CollectionRunnerAgent;
