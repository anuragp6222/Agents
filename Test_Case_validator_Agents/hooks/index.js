/**
 * Hooks Module
 * 
 * Pre and post processing hooks for the test validation workflow.
 * Customize these to add your own logic before/after each phase.
 */

const chalk = require('chalk');
const fs = require('fs-extra');
const path = require('path');

/**
 * Pre-Run Hook
 * Called before running Newman tests
 * 
 * @param {Object} inputFiles - Input file paths
 */
async function preRunHook(inputFiles) {
    console.log(chalk.gray('\n  [Hook] Pre-run: Validating input files...'));
    
    // Validate collection exists
    if (!inputFiles.collection || !(await fs.pathExists(inputFiles.collection))) {
        throw new Error('Postman collection file not found');
    }
    
    // Validate collection is valid JSON
    try {
        const collection = await fs.readJson(inputFiles.collection);
        if (!collection.info || !collection.item) {
            throw new Error('Invalid Postman collection structure');
        }
        console.log(chalk.gray(`  [Hook] Collection validated: ${collection.info.name}`));
    } catch (error) {
        throw new Error(`Invalid collection file: ${error.message}`);
    }
    
    // Validate environment if provided
    if (inputFiles.environment && await fs.pathExists(inputFiles.environment)) {
        try {
            const env = await fs.readJson(inputFiles.environment);
            console.log(chalk.gray(`  [Hook] Environment validated: ${env.name || 'Unnamed'}`));
        } catch (error) {
            console.log(chalk.yellow(`  [Hook] Warning: Environment file may be invalid`));
        }
    }
    
    console.log(chalk.gray('  [Hook] Pre-run: Complete\n'));
}

/**
 * Post-Run Hook
 * Called after Newman tests complete
 * 
 * @param {Object} runResults - Results from Newman run
 */
async function postRunHook(runResults) {
    console.log(chalk.gray('\n  [Hook] Post-run: Processing results...'));
    
    if (runResults.parsedResults) {
        const stats = runResults.parsedResults.run?.stats;
        if (stats) {
            console.log(chalk.gray(`  [Hook] Requests: ${stats.requests?.total || 0}`));
            console.log(chalk.gray(`  [Hook] Assertions: ${stats.assertions?.total || 0} (${stats.assertions?.failed || 0} failed)`));
        }
    }
    
    console.log(chalk.gray('  [Hook] Post-run: Complete\n'));
}

/**
 * Pre-Analysis Hook
 * Called before analyzing test results
 * 
 * @param {Object} runResults - Results from Newman run
 */
async function preAnalysisHook(runResults) {
    console.log(chalk.gray('\n  [Hook] Pre-analysis: Preparing data...'));
    
    // Add any custom pre-processing here
    // For example, filtering out known flaky tests
    
    console.log(chalk.gray('  [Hook] Pre-analysis: Complete\n'));
}

/**
 * Post-Analysis Hook
 * Called after analysis is complete
 * 
 * @param {Object} analysisResults - Results from analysis
 */
async function postAnalysisHook(analysisResults) {
    console.log(chalk.gray('\n  [Hook] Post-analysis: Finalizing...'));
    
    // Log summary
    console.log(chalk.gray(`  [Hook] Test Script Issues: ${analysisResults.testScriptIssues?.length || 0}`));
    console.log(chalk.gray(`  [Hook] Developer Bugs: ${analysisResults.developerBugs?.length || 0}`));
    
    // Add any custom post-processing here
    // For example, sending notifications
    
    console.log(chalk.gray('  [Hook] Post-analysis: Complete\n'));
}

/**
 * Custom Hook: Before Fix
 * Add your own hooks by exporting them
 */
async function beforeFixHook(issues) {
    // Custom logic before fixing issues
}

/**
 * Custom Hook: After Report
 * Add your own hooks by exporting them
 */
async function afterReportHook(report) {
    // Custom logic after generating report
    // For example, sending email or Slack notification
}

module.exports = {
    preRunHook,
    postRunHook,
    preAnalysisHook,
    postAnalysisHook,
    beforeFixHook,
    afterReportHook
};
