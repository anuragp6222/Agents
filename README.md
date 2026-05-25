# Copilot Test Strategy Multi-Agent System

## 🎯 Overview

This is a multi-agent system for GitHub Copilot that generates comprehensive, production-grade test strategies. When you provide project details, the agents collaborate to produce a detailed test strategy document covering every aspect of quality engineering.

## 📁 Agent Structure

```
.github/agents/
├── test-strategy.agent.md          # 🎯 Main Orchestrator (start here)
├── requirement-analyzer.agent.md   # 📋 Requirement Decomposition
├── edge-case-hunter.agent.md       # 🔍 Edge Cases & Boundaries
├── test-design.agent.md            # ✏️  Test Case Design
├── automation-strategist.agent.md  # 🤖 Automation Framework Strategy
├── risk-analyzer.agent.md          # ⚠️  Risk-Based Testing
└── nonfunctional-tester.agent.md   # 🏋️ Performance, Security, Accessibility
```

## 🚀 How to Use

### Method 1: Full Strategy (Recommended)

In VS Code Copilot Chat, invoke the main orchestrator:

```
@teststrategy

Here's my project:
- [Paste your project description]
- [Tech stack details]
- [Sample code or API specs]
- [User stories or requirements]
- [Any existing documentation]
```

### Method 2: Individual Agents

You can invoke specific agents for targeted analysis:

```
@requirement-analyzer Analyze these user stories: [paste stories]

@edge-case-hunter Find edge cases for this payment flow: [paste details]

@test-design Design test cases for the user registration module: [paste specs]

@automation-strategist Recommend automation framework for: [paste tech stack]

@risk-analyzer Assess testing risks for this release: [paste context]

@nonfunctional-tester Design performance tests for: [paste architecture]
```

## 📝 What to Provide

For the best output, give the agents as much context as possible:

### Minimum Input
- Project name and description
- Core features/functionality
- Tech stack (languages, frameworks, databases)

### Ideal Input
- Detailed requirements or user stories
- Architecture diagram or description
- API documentation or sample endpoints
- Sample code or repository structure
- Database schema
- Deployment environment details
- User personas and workflows
- Compliance/regulatory requirements
- Known issues or technical debt
- Team size and skill levels
- Release cadence and deadlines

## 📤 Output

The agents produce a complete **Test Strategy Document** in Markdown format containing:

1. Executive Summary
2. Requirements Analysis & Traceability
3. Risk Register with RPN scoring
4. Comprehensive Edge Case Catalog
5. Detailed Test Cases (with steps, data, expected results)
6. Automation Strategy with tool recommendations
7. Performance & Security Testing Plans
8. Coverage Matrix
9. Test Execution Timeline
10. Recommendations & Next Steps

## 💡 Tips for Best Results

1. **More context = better strategy** — Don't hold back on details
2. **Include sample data** — Helps agents understand data edge cases
3. **Mention constraints** — Budget, timeline, team size affect recommendations
4. **State your concerns** — If you're worried about a specific area, mention it
5. **Iterate** — Ask follow-up questions to dive deeper into any section
