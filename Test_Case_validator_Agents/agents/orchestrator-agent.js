/**
 * Orchestrator Agent
 * 
 * Coordinates all other agents and manages the workflow.
 * Responsible for:
 * - Workflow management
 * - Agent coordination
 * - State management
 * - Result aggregation
 */

const chalk = require('chalk');
const ora = require('ora');
const path = require('path');
const fs = require('fs-extra');

class OrchestratorAgent {
    constructor(agents, config) {
        this.agents = agents;
        this.config = config;
        this.state = {
            phase: 'idle',
            results: {},
            errors: []
        };
    }

    /**
     * Main execution method
     */
    async execute(inputFiles, mode, hooks) {
        const startTime = Date.now();
        
        console.log(chalk.blue('\n🎯 Orchestrator Agent: Starting workflow...\n'));
        
        const result = {
            summary: {
                totalTests: 0,
                passed: 0,
                failed: 0,
                testScriptIssues: 0,
                developerBugs: 0
            },
            outputs: {}
        };

        try {
            // Phase 1: Run Collection
            if (['full', 'analyze-only'].includes(mode)) {
                await this.runPhase('collection-run', async () => {
                    if (hooks.preRunHook) await hooks.preRunHook(inputFiles);
                    
                    this.state.runResults = await this.agents.runner.run(
                        inputFiles.collection,
                        inputFiles.environment
                    );
                    
                    if (hooks.postRunHook) await hooks.postRunHook(this.state.runResults);
                    
                    result.outputs.htmlReport = this.state.runResults.htmlReport;
                    result.outputs.jsonResults = this.state.runResults.jsonResults;
                });
            }

            // Phase 2: Analyze Results
            if (['full', 'analyze-only'].includes(mode)) {
                await this.runPhase('analysis', async () => {
                    if (hooks.preAnalysisHook) await hooks.preAnalysisHook(this.state.runResults);
                    
                    this.state.analysisResults = await this.agents.analyzer.analyze(
                        this.state.runResults,
                        inputFiles.apiSpec
                    );
                    
                    if (hooks.postAnalysisHook) await hooks.postAnalysisHook(this.state.analysisResults);
                    
                    // Update summary
                    result.summary.totalTests = this.state.analysisResults.totalTests;
                    result.summary.passed = this.state.analysisResults.passed;
                    result.summary.failed = this.state.analysisResults.failed;
                    result.summary.testScriptIssues = this.state.analysisResults.testScriptIssues.length;
                    result.summary.developerBugs = this.state.analysisResults.developerBugs.length;
                });
            }

            // Phase 3: Fix Test Script Issues
            if (['full', 'fix-only'].includes(mode) && this.state.analysisResults?.testScriptIssues?.length > 0) {
                await this.runPhase('defect-fixing', async () => {
                    this.state.fixResults = await this.agents.fixer.fix(
                        inputFiles.collection,
                        this.state.analysisResults.testScriptIssues
                    );
                    
                    result.outputs.fixedCollection = this.state.fixResults.fixedCollectionPath;
                });
            }

            // Phase 4: Generate Bug Report
            if (['full', 'report-only'].includes(mode)) {
                await this.runPhase('bug-reporting', async () => {
                    this.state.bugReport = await this.agents.reporter.generateReport(
                        this.state.analysisResults?.developerBugs || [],
                        inputFiles
                    );
                    
                    result.outputs.bugReport = this.state.bugReport.reportPath;
                });
            }

            // Phase 5: Generate Allure Report
            if (['full'].includes(mode)) {
                await this.runPhase('allure-generation', async () => {
                    await this.agents.runner.generateAllureReport();
                    result.outputs.allureReport = path.resolve(this.config.paths.allureReport);
                });
            }

            const duration = ((Date.now() - startTime) / 1000).toFixed(2);
            console.log(chalk.green(`\n✓ Workflow completed in ${duration}s\n`));
            
            return result;

        } catch (error) {
            this.state.errors.push(error);
            throw error;
        }
    }

    /**
     * Run a phase with logging
     */
    async runPhase(phaseName, action) {
        this.state.phase = phaseName;
        const spinner = ora(`Phase: ${phaseName}`).start();
        
        try {
            await action();
            spinner.succeed(`Phase: ${phaseName} completed`);
        } catch (error) {
            spinner.fail(`Phase: ${phaseName} failed`);
            throw error;
        }
    }

    /**
     * Get current state
     */
    getState() {
        return this.state;
    }
}

module.exports = OrchestratorAgent;
