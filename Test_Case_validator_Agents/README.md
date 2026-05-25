# 🧪 API Test Validator - Multi-Agent System

An intelligent multi-agent system powered by Claude AI for automated API test validation, defect analysis, and bug reporting.

## 🌟 Features

- **🏃 Automated Test Execution** - Run Postman collections using Newman
- **🔍 Intelligent Analysis** - Claude AI analyzes test failures
- **🔧 Auto-Fix Test Scripts** - Automatically fix test script issues
- **📝 Bug Reports** - Generate comprehensive developer bug reports
- **📊 Multiple Report Formats** - HTML, Allure, JSON, CSV, Markdown

## 📁 Project Structure

```
Test_Case_validator/
├── input/                      # Place your input files here
│   ├── *.postman_collection.json
│   ├── *.postman_environment.json
│   └── *.openapi.json (optional)
├── output/                     # All outputs go here
│   ├── reports/               # HTML and JSON test reports
│   ├── bug-reports/           # Developer bug reports
│   ├── fixed-collections/     # Auto-fixed collections
│   ├── allure-results/        # Allure raw results
│   └── allure-report/         # Allure HTML report
├── agents/                     # Agent implementations
│   ├── orchestrator-agent.js  # Workflow coordinator
│   ├── collection-runner-agent.js
│   ├── test-analyzer-agent.js
│   ├── defect-fixer-agent.js
│   └── bug-reporter-agent.js
├── hooks/                      # Pre/post processing hooks
│   └── index.js
├── skills/                     # Reusable skills
│   └── index.js
├── config/                     # Configuration
│   └── config.json
├── templates/                  # Report templates
│   └── bug-report-template.md
├── main.js                     # Entry point
├── package.json
├── .env.example
└── README.md
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd C:\Users\AnuragPandey3\Documents\Test_Case_validator
npm install
npm run install-deps
```

### 2. Configure API Key

```bash
# Copy .env.example to .env
copy .env.example .env

# Edit .env and add your Anthropic API key
ANTHROPIC_API_KEY=your_key_here
```

### 3. Add Input Files

Place your files in the `input/` folder:
- `*.postman_collection.json` - Your Postman collection (required)
- `*.postman_environment.json` - Environment file (optional)
- `*.openapi.json` - API specification (optional, improves analysis)

### 4. Run the Validator

```bash
# Full workflow (run, analyze, fix, report)
npm start

# Or with specific mode
npm run validate        # Full validation
npm run analyze         # Analyze only
npm run fix            # Fix only
npm run report         # Report only
```

## 🤖 Agents

### 1. Orchestrator Agent
Coordinates all other agents and manages the workflow.

### 2. Collection Runner Agent
Executes Postman collections using Newman with multiple reporters.

### 3. Test Analyzer Agent
Uses Claude AI to analyze test failures and categorize them:
- **TEST_SCRIPT_ISSUE** - Problems with the test script itself
- **SERVER_ERROR_500** - Server crashes instead of validation errors
- **INVALID_ENUM_ACCEPTED** - Invalid enum values accepted
- **MISSING_VALIDATION** - Input validation missing
- **AUTH_ERROR** - Authentication/authorization issues
- **DATA_CONFLICT** - Test data conflicts (409)
- **CONTRACT_MISMATCH** - Response doesn't match API spec

### 4. Defect Fixer Agent
Automatically fixes test script issues using Claude AI.

### 5. Bug Reporter Agent
Generates comprehensive bug reports for developers in multiple formats.

## ⚡ Hooks

Customize the workflow by editing `hooks/index.js`:

```javascript
// Pre-run hook - before tests execute
async function preRunHook(inputFiles) {
    // Add custom validation or setup
}

// Post-run hook - after tests complete
async function postRunHook(runResults) {
    // Add custom processing or notifications
}

// Pre-analysis hook - before analysis
async function preAnalysisHook(runResults) {
    // Add custom filtering
}

// Post-analysis hook - after analysis
async function postAnalysisHook(analysisResults) {
    // Add notifications (Slack, email, etc.)
}
```

## 📊 Output Files

After running, find your results in `output/`:

| File | Description |
|------|-------------|
| `reports/test_report_*.html` | HTMLextra test report |
| `reports/test_results_*.json` | Raw Newman JSON results |
| `bug-reports/developer_bugs_*.md` | Markdown bug report |
| `bug-reports/developer_bugs_*.csv` | CSV for issue tracker import |
| `bug-reports/developer_bugs_*.json` | JSON for programmatic access |
| `fixed-collections/*.json` | Auto-fixed collection |
| `allure-report/index.html` | Allure test report |

## 🔧 Configuration

Edit `config/config.json`:

```json
{
  "api": {
    "baseUrl": "http://localhost:8080"
  },
  "newman": {
    "timeout": 120000,
    "delayRequest": 200
  },
  "claude": {
    "model": "claude-sonnet-4-20250514",
    "maxTokens": 4096
  }
}
```

## 📋 Bug Report Sample

The generated bug report includes:

```markdown
# Bug Report

## SERVER_ERROR_500

### 1. TC_US4_010 - 2-char destination returns 400 (BVA min-1)

| Field | Value |
|-------|-------|
| Endpoint | GET /tours/destinations?destination=Pu |
| Expected Status | 400 |
| Actual Status | 500 |
| Severity | 🔴 HIGH |

**Analysis:**
Server crashes with 500 error instead of validation error

**Recommendation:**
Add input validation to return 400 Bad Request
```

## 🔄 Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    INPUT FOLDER                              │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐           │
│  │ Collection  │ │ Environment │ │  API Spec   │           │
│  └──────┬──────┘ └──────┬──────┘ └──────┬──────┘           │
└─────────┼───────────────┼───────────────┼───────────────────┘
          │               │               │
          ▼               ▼               ▼
┌─────────────────────────────────────────────────────────────┐
│                  ORCHESTRATOR AGENT                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Phase 1: Collection Runner Agent                      │   │
│  │  → Execute Newman tests                               │   │
│  │  → Generate HTML, JSON, Allure reports               │   │
│  └──────────────────────────────────────────────────────┘   │
│                          │                                   │
│                          ▼                                   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ Phase 2: Test Analyzer Agent (Claude AI)              │   │
│  │  → Analyze failures                                   │   │
│  │  → Categorize: Test Issue vs Developer Bug           │   │
│  └──────────────────────────────────────────────────────┘   │
│                          │                                   │
│           ┌──────────────┼──────────────┐                   │
│           ▼                              ▼                   │
│  ┌─────────────────┐           ┌─────────────────┐          │
│  │ Defect Fixer    │           │ Bug Reporter    │          │
│  │ Agent           │           │ Agent           │          │
│  │ (Test Issues)   │           │ (Dev Bugs)      │          │
│  └─────────────────┘           └─────────────────┘          │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    OUTPUT FOLDER                             │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐   │
│  │ HTML      │ │ Bug Report│ │ Fixed     │ │ Allure    │   │
│  │ Report    │ │ (MD/CSV)  │ │ Collection│ │ Report    │   │
│  └───────────┘ └───────────┘ └───────────┘ └───────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 📝 Usage Examples

### Run Full Validation
```bash
npm start
```

### Run with Verbose Output
```bash
node main.js --mode full --verbose
```

### Analyze Only (Skip Fixing)
```bash
node main.js --mode analyze-only
```

### Generate Bug Report from Previous Results
```bash
node main.js --mode report-only
```

## 🔗 Integration

### Import to Jira
Use the CSV file from `output/bug-reports/` to bulk import issues.

### CI/CD Integration
Add to your pipeline:
```yaml
- name: Run API Tests
  run: |
    cd Test_Case_validator
    npm install
    npm start
```

### Share Allure Report
```bash
# Serve locally
npx serve output/allure-report -p 5000

# Or upload to cloud storage
aws s3 sync output/allure-report s3://your-bucket/reports/
```

## 📞 Support

For issues or questions, check the generated logs in the output folder.

---

*Powered by Claude AI | Built for QA Teams*
