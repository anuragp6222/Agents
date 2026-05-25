/**
 * API Test Validator - Main Orchestrator
 * 
 * Multi-agent system for automated API test validation,
 * defect analysis, fixing, and bug reporting.
 */

require('dotenv').config();
const { program } = require('commander');
const chalk = require('chalk');
const ora = require('ora');
const fs = require('fs-extra');
const path = require('path');

// Import Agents
const CollectionRunnerAgent = require('./agents/collection-runner-agent');
const TestAnalyzerAgent = require('./agents/test-analyzer-agent');
const DefectFixerAgent = require('./agents/defect-fixer-agent');
const BugReporterAgent = require('./agents/bug-reporter-agent');
const OrchestratorAgent = require('./agents/orchestrator-agent');

// Import Hooks
const { preRunHook, postRunHook, preAnalysisHook, postAnalysisHook } = require('./hooks');

// Import Config
const config = require('./config/config.json');

// Banner
function showBanner() {
    console.log(chalk.cyan(`
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║       🧪 API TEST VALIDATOR - Multi-Agent System 🤖          ║
║                                                               ║
║   Powered by Claude AI                                        ║
║   Version 1.0.0                                               ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
    `));
}

// Verify environment
function verifyEnvironment() {
    if (!process.env.ANTHROPIC_API_KEY) {
        console.log(chalk.red('\n❌ Error: ANTHROPIC_API_KEY not found in environment'));
        console.log(chalk.yellow('   Please create a .env file with your API key'));
        console.log(chalk.gray('   Copy .env.example to .env and add your key\n'));
        process.exit(1);
    }
}

// Ensure directories exist
async function ensureDirectories() {
    const dirs = Object.values(config.paths);
    for (const dir of dirs) {
        await fs.ensureDir(path.resolve(__dirname, dir));
    }
}

// Find input files
async function findInputFiles() {
    const inputDir = path.resolve(__dirname, config.paths.input);
    
    const files = await fs.readdir(inputDir);
    
    const collection = files.find(f => f.endsWith('.postman_collection.json'));
    const environment = files.find(f => f.endsWith('.postman_environment.json'));
    const apiSpec = files.find(f => f.includes('openapi') && f.endsWith('.json'));
    
    if (!collection) {
        throw new Error('No Postman collection found in input folder');
    }
    
    return {
        collection: collection ? path.join(inputDir, collection) : null,
        environment: environment ? path.join(inputDir, environment) : null,
        apiSpec: apiSpec ? path.join(inputDir, apiSpec) : null
    };
}

// Main execution
async function main(options) {
    showBanner();
    verifyEnvironment();
    
    const spinner = ora('Initializing agents...').start();
    
    try {
        await ensureDirectories();
        
        // Find input files
        spinner.text = 'Locating input files...';
        const inputFiles = await findInputFiles();
        
        console.log(chalk.green('\n✓ Input files found:'));
        console.log(chalk.gray(`  Collection: ${path.basename(inputFiles.collection)}`));
        console.log(chalk.gray(`  Environment: ${inputFiles.environment ? path.basename(inputFiles.environment) : 'Not provided'}`));
        console.log(chalk.gray(`  API Spec: ${inputFiles.apiSpec ? path.basename(inputFiles.apiSpec) : 'Not provided'}\n`));
        
        // Initialize agents
        spinner.text = 'Initializing agents...';
        const agents = {
            runner: new CollectionRunnerAgent(config),
            analyzer: new TestAnalyzerAgent(config),
            fixer: new DefectFixerAgent(config),
            reporter: new BugReporterAgent(config)
        };
        
        const orchestrator = new OrchestratorAgent(agents, config);
        
        spinner.succeed('Agents initialized');
        
        // Execute based on mode
        const mode = options.mode || 'full';
        
        console.log(chalk.blue(`\n📋 Execution Mode: ${mode.toUpperCase()}\n`));
        
        const result = await orchestrator.execute(inputFiles, mode, {
            preRunHook,
            postRunHook,
            preAnalysisHook,
            postAnalysisHook
        });
        
        // Summary
        console.log(chalk.cyan('\n═══════════════════════════════════════════════════════════════'));
        console.log(chalk.cyan('                    EXECUTION SUMMARY                          '));
        console.log(chalk.cyan('═══════════════════════════════════════════════════════════════\n'));
        
        console.log(chalk.white(`Total Tests:        ${result.summary.totalTests}`));
        console.log(chalk.green(`Passed:             ${result.summary.passed}`));
        console.log(chalk.red(`Failed:             ${result.summary.failed}`));
        console.log(chalk.yellow(`Test Script Issues: ${result.summary.testScriptIssues}`));
        console.log(chalk.magenta(`Developer Bugs:     ${result.summary.developerBugs}`));
        
        console.log(chalk.cyan('\n═══════════════════════════════════════════════════════════════\n'));
        
        console.log(chalk.green('📁 Output Files:'));
        if (result.outputs.htmlReport) {
            console.log(chalk.gray(`   HTML Report:    ${result.outputs.htmlReport}`));
        }
        if (result.outputs.bugReport) {
            console.log(chalk.gray(`   Bug Report:     ${result.outputs.bugReport}`));
        }
        if (result.outputs.fixedCollection) {
            console.log(chalk.gray(`   Fixed Collection: ${result.outputs.fixedCollection}`));
        }
        if (result.outputs.allureReport) {
            console.log(chalk.gray(`   Allure Report:  ${result.outputs.allureReport}`));
        }
        
        console.log(chalk.green('\n✓ Process completed successfully!\n'));
        
    } catch (error) {
        spinner.fail('Process failed');
        console.error(chalk.red(`\n❌ Error: ${error.message}\n`));
        if (process.env.DEBUG) {
            console.error(error.stack);
        }
        process.exit(1);
    }
}

// CLI Setup
program
    .name('api-test-validator')
    .description('Multi-agent API test validation system')
    .version('1.0.0')
    .option('-m, --mode <mode>', 'Execution mode: full, analyze-only, fix-only, report-only', 'full')
    .option('-v, --verbose', 'Enable verbose output')
    .action(main);

program.parse();
