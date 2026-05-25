"""
Generate Test Plan .docx from the markdown content.
Uses python-docx to create a professionally formatted Word document.
"""
import re
import os
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

def set_cell_shading(cell, color):
    """Set cell background color."""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def create_test_plan():
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    
    # Configure heading styles
    for i in range(1, 4):
        heading_style = doc.styles[f'Heading {i}']
        heading_style.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
        heading_style.font.name = 'Calibri'
    
    doc.styles['Heading 1'].font.size = Pt(16)
    doc.styles['Heading 2'].font.size = Pt(14)
    doc.styles['Heading 3'].font.size = Pt(12)

    # ======================== COVER PAGE ========================
    for _ in range(4):
        doc.add_paragraph()
    
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run('TEST PLAN')
    run.bold = True
    run.font.size = Pt(28)
    run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    
    doc.add_paragraph()
    
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('Travel Agency Operations System')
    run.bold = True
    run.font.size = Pt(18)
    run.font.color.rgb = RGBColor(0x2E, 0x75, 0xB6)
    
    doc.add_paragraph()
    doc.add_paragraph()
    
    # Document info table on cover
    info_table = doc.add_table(rows=5, cols=2)
    info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_data = [
        ('Document Title', 'Test Plan — Travel Agency Operations System'),
        ('Version', '1.0'),
        ('Date', 'May 3, 2026'),
        ('Status', 'Draft'),
        ('Author', 'QA Team'),
    ]
    for i, (key, val) in enumerate(info_data):
        info_table.rows[i].cells[0].text = key
        info_table.rows[i].cells[1].text = val
        info_table.rows[i].cells[0].paragraphs[0].runs[0].bold = True if info_table.rows[i].cells[0].paragraphs[0].runs else None
        for cell in info_table.rows[i].cells:
            for paragraph in cell.paragraphs:
                paragraph.style.font.size = Pt(11)
    
    doc.add_page_break()
    
    # ======================== REVISION HISTORY ========================
    doc.add_heading('Revision History', level=1)
    table = doc.add_table(rows=2, cols=4)
    table.style = 'Table Grid'
    headers = ['Version', 'Date', 'Author', 'Description']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    
    row_data = ['1.0', '03-May-2026', 'QA Team', 'Initial version — complete test plan']
    for i, val in enumerate(row_data):
        table.rows[1].cells[i].text = val
    
    doc.add_paragraph()
    doc.add_page_break()
    
    # ======================== TABLE OF CONTENTS ========================
    doc.add_heading('Table of Contents', level=1)
    toc_items = [
        '1. Introduction',
        '2. Scope of Work',
        '   2.1 Components and Functions to be Tested',
        '   2.2 Components and Functions NOT to be Tested',
        '   2.3 Third-Party Components',
        '3. Quality and Acceptance Criteria',
        '4. Critical Success Factors',
        '5. Risk Assessment',
        '6. Resources',
        '   6.1 Key Project Resources',
        '   6.2 Test Team',
        '   6.3 Test Environment',
        '   6.3.1 Test Tools',
        '7. Test Documentation and Deliverables',
        '8. Test Strategy',
        '   8.1 Entry Criteria',
        '   8.2 Test Methods',
        '   8.3 Test Types',
        '   8.4 Test Levels',
        '   8.5 Bug and Documentation Tracking',
        '   8.5.1 Bug Severity Definitions',
        '9. Testing Schedule',
        'Appendix A: User Story to Test Coverage Mapping',
        'Appendix B: Test Environment Access',
    ]
    for item in toc_items:
        p = doc.add_paragraph(item)
        p.paragraph_format.space_after = Pt(2)
    
    doc.add_page_break()
    
    # ======================== RELATED ARTIFACTS ========================
    doc.add_heading('Related Artifacts', level=1)
    table = doc.add_table(rows=4, cols=3)
    table.style = 'Table Grid'
    headers = ['#', 'Document Name', 'Location']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    data = [
        ('1', 'System Description (project_desc.md)', 'inputs/project-docs/'),
        ('2', 'User Stories (userstory.md)', 'inputs/project-docs/'),
        ('3', 'PID Test Plan Template', 'inputs/company-template/'),
    ]
    for r, row_data in enumerate(data, 1):
        for c, val in enumerate(row_data):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    # ======================== ABBREVIATIONS ========================
    doc.add_heading('Abbreviations', level=1)
    abbrevs = [
        ('API', 'Application Programming Interface'),
        ('BDD', 'Behavior-Driven Development'),
        ('CAPTCHA', 'Completely Automated Public Turing test to tell Computers and Humans Apart'),
        ('CI/CD', 'Continuous Integration / Continuous Delivery'),
        ('CRUD', 'Create, Read, Update, Delete'),
        ('EPAM DIAL', 'EPAM Distributed Intelligent Abstraction Layer'),
        ('JWT', 'JSON Web Token'),
        ('NIST', 'National Institute of Standards and Technology'),
        ('OAuth', 'Open Authorization'),
        ('OWASP', 'Open Web Application Security Project'),
        ('PII', 'Personally Identifiable Information'),
        ('QA', 'Quality Assurance'),
        ('RBAC', 'Role-Based Access Control'),
        ('REST', 'Representational State Transfer'),
        ('TA', 'Travel Agent'),
        ('UAT', 'User Acceptance Testing'),
        ('WCAG', 'Web Content Accessibility Guidelines'),
    ]
    table = doc.add_table(rows=len(abbrevs)+1, cols=2)
    table.style = 'Table Grid'
    table.rows[0].cells[0].text = 'Abbreviation'
    table.rows[0].cells[1].text = 'Description'
    for cell in table.rows[0].cells:
        cell.paragraphs[0].runs[0].bold = True
        set_cell_shading(cell, '1F3A5F')
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for i, (abbr, desc) in enumerate(abbrevs, 1):
        table.rows[i].cells[0].text = abbr
        table.rows[i].cells[1].text = desc
    
    doc.add_page_break()
    
    # ======================== 1. INTRODUCTION ========================
    doc.add_heading('1. Introduction', level=1)
    
    doc.add_heading('1.1 Purpose', level=2)
    doc.add_paragraph(
        'This Test Plan document describes the testing approach, scope, resources, schedule, and activities '
        'required to validate the Travel Agency Operations System. It serves as a comprehensive guide for the '
        'QA team to execute a structured, risk-driven testing strategy ensuring the application meets all '
        'functional, performance, security, and usability requirements before release.'
    )
    
    doc.add_heading('1.2 Project Overview', level=2)
    doc.add_paragraph(
        'The Travel Agency Operations System is a full-stack web application built on a layered Spring Boot '
        'RBAC-enabled architecture, deployed in a Kubernetes-ready environment. The system supports three '
        'primary user roles (Customer, Travel Agent, Admin) and integrates AI-powered services for automated '
        'feedback moderation and business analytics.'
    )
    doc.add_paragraph('The application covers:')
    modules = [
        'Authentication & Profile Management — Registration, login, CAPTCHA, OAuth2, email verification, password recovery',
        'Tour Discovery — Browsing, filtering, viewing detailed tour information',
        'Booking Lifecycle — Creating, updating, canceling bookings, document uploads, status management',
        'Customer Feedback — Submitting, updating feedback with AI-powered moderation',
        'Reporting & Analytics — Automated weekly reports, agent performance metrics, sales statistics, AI-driven analytics',
        'Admin Operations — Role management, feedback moderation, dashboard operations',
    ]
    for m in modules:
        doc.add_paragraph(m, style='List Bullet')
    
    doc.add_heading('1.3 Document Scope', level=2)
    doc.add_paragraph(
        'This document covers testing activities for all 19 user stories (US_1 through US_17, US_AI_01, US_AI_02) '
        'across all application modules. It defines entry/exit criteria, test types, test levels, risk mitigation '
        'strategies, tooling, environment requirements, and the testing schedule.'
    )
    
    doc.add_heading('1.4 Intended Audience', level=2)
    audience = [
        'QA Engineers and Automation Engineers',
        'Project Manager / Scrum Master',
        'Development Team (Backend & Frontend Engineers)',
        'DevOps Engineer',
        'Product Owner / Stakeholders',
    ]
    for a in audience:
        doc.add_paragraph(a, style='List Bullet')
    
    doc.add_page_break()
    
    # ======================== 2. SCOPE OF WORK ========================
    doc.add_heading('2. Scope of Work', level=1)
    
    doc.add_heading('2.1 Components and Functions to be Tested', level=2)
    
    # Components Table
    components = [
        ('1', 'Authentication & Profile', 'US_1, US_2, US_3, US_12, US_13, US_14, US_16, US_17',
         'User registration with field validation; Login/logout functionality; Automatic role assignment; CAPTCHA verification; Social login via OAuth2/OIDC; Password recovery; Secure email verification; Profile update with email change verification'),
        ('2', 'Tour Discovery', 'US_4, US_5',
         'Browse available tours; Filter by destination, duration, meal plan, guests, resort type; View detailed tour information; Hide fully-booked tours; Modify tour parameters from detail page'),
        ('3', 'Booking Lifecycle', 'US_6, US_7, US_8',
         'Tour booking with form validation; Overbooking prevention; Automatic TA assignment; Document upload; Booking management by TA; Cancellation rules (10-day deadline); Auto status update to "Finished"; Secure booking access'),
        ('4', 'Customer Feedback', 'US_9, US_AI_01',
         'Feedback submission (star rating + comment); Feedback update and visibility; AI-powered moderation via Azure OpenAI; Moderation results processing; Fallback to manual moderation; Responsible AI compliance'),
        ('5', 'Reporting & Analytics', 'US_10, US_AI_02',
         'Automated weekly report generation; Agent performance report; Sales statistics; Email distribution (CSV/Excel); AI business analysis via EPAM DIAL; PII masking; Async processing'),
        ('6', 'Admin Operations', 'US_11, US_15',
         'Admin dashboard (TA list, Admin list, Reports); Feedback moderation panel; Role management (add, block, activate, archive); Filter feedback; RBAC enforcement; Pagination'),
        ('7', 'Security & Access Control', 'Cross-cutting',
         'RBAC at API level; Session/token management; Password complexity (NIST); Brute-force prevention; Rate limiting; Secure credential storage'),
        ('8', 'External Integrations', 'Cross-cutting',
         'Email service; CAPTCHA provider; OAuth providers; Azure OpenAI moderation; EPAM DIAL analytics'),
    ]
    
    table = doc.add_table(rows=len(components)+1, cols=4)
    table.style = 'Table Grid'
    headers = ['#', 'Module / Component', 'User Stories', 'Functions to Test']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(components, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    doc.add_heading('2.2 Components and Functions NOT to be Tested', level=2)
    excluded = [
        ('1', 'Third-party OAuth provider internal logic', 'External service — tested via integration contract only'),
        ('2', 'Azure OpenAI model accuracy/bias', 'External AI service responsibility — only integration and fallback tested'),
        ('3', 'EPAM DIAL internal processing', 'External service — only API contract and response handling tested'),
        ('4', 'CAPTCHA provider challenge generation', 'External service — only validation flow tested'),
        ('5', 'Email delivery infrastructure', 'External service — only trigger mechanism and content validated'),
        ('6', 'Kubernetes cluster management', 'Infrastructure team responsibility'),
        ('7', 'Database engine internals', 'Only data integrity and query correctness verified'),
        ('8', 'Frontend pixel-perfect rendering', 'Out of scope — functional validation only'),
    ]
    table = doc.add_table(rows=len(excluded)+1, cols=3)
    table.style = 'Table Grid'
    headers = ['#', 'Component / Function', 'Reason for Exclusion']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(excluded, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    doc.add_heading('2.3 Third-Party Components', level=2)
    third_party = [
        ('1', 'Azure OpenAI (Moderation)', 'Azure OpenAI SDK', 'REST API', 'Contract testing + fallback validation'),
        ('2', 'EPAM DIAL (Analytics)', 'Azure OpenAI SDK', 'REST API', 'Contract testing + timeout handling'),
        ('3', 'OAuth Providers (Google, Facebook)', 'OAuth2 / OIDC', 'Redirect-based', 'Integration flow + error handling'),
        ('4', 'CAPTCHA Provider', 'External API', 'Server-side verification', 'Validation flow + accessibility'),
        ('5', 'Email Service', 'SMTP / External', 'Async trigger', 'Trigger validation + content verification'),
        ('6', 'MySQL / PostgreSQL', 'Latest stable', 'JPA/Hibernate', 'Data integrity + migration testing'),
        ('7', 'Spring Security', '6.x', 'Framework', 'RBAC enforcement + session testing'),
    ]
    table = doc.add_table(rows=len(third_party)+1, cols=5)
    table.style = 'Table Grid'
    headers = ['#', 'Component', 'Version/Provider', 'Integration Type', 'Testing Approach']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(third_party, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_page_break()
    
    # ======================== 3. QUALITY AND ACCEPTANCE CRITERIA ========================
    doc.add_heading('3. Quality and Acceptance Criteria', level=1)
    
    doc.add_heading('3.1 Quality Criteria', level=2)
    quality = [
        ('1', 'Functional Correctness', 'All 19 user stories pass acceptance criteria', '100% of acceptance criteria validated'),
        ('2', 'Security Compliance', 'NIST SP 800-63B and OWASP standards met', 'Zero critical/high security vulnerabilities'),
        ('3', 'API Reliability', 'All REST endpoints return correct responses', '100% API contract coverage'),
        ('4', 'Data Integrity', 'No data corruption or loss across operations', 'Zero data integrity failures'),
        ('5', 'Integration Stability', 'External services integrate correctly with fallbacks', 'All integration points validated'),
        ('6', 'RBAC Enforcement', 'Role-based access strictly enforced', 'Zero unauthorized access incidents'),
        ('7', 'Business Rules', 'Overbooking prevention, cancellation deadlines work', '100% business rule validation'),
        ('8', 'Accessibility', 'CAPTCHA accessible (audio alternatives)', 'WCAG 2.1 compliance for CAPTCHA'),
    ]
    table = doc.add_table(rows=len(quality)+1, cols=4)
    table.style = 'Table Grid'
    headers = ['#', 'Quality Attribute', 'Criteria', 'Measurement']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(quality, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    doc.add_heading('3.2 Acceptance Criteria (Exit Criteria)', level=2)
    exit_criteria = [
        ('1', 'All Smoke test cases passed', '100%'),
        ('2', 'All Critical Path test cases passed', '100%'),
        ('3', 'Extended test cases passed', '≥ 95%'),
        ('4', 'No open Critical (S1) or Major (S2) defects', '0 open'),
        ('5', 'All HIGH-risk areas validated', '100% coverage'),
        ('6', 'Test automation coverage for API tests', '≥ 80%'),
        ('7', 'Test automation coverage for UI smoke tests', '≥ 70%'),
        ('8', 'All security test scenarios executed', '100%'),
        ('9', 'Performance benchmarks met', 'Response time < 3s (95th percentile)'),
    ]
    table = doc.add_table(rows=len(exit_criteria)+1, cols=3)
    table.style = 'Table Grid'
    headers = ['#', 'Criterion', 'Target']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(exit_criteria, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_page_break()
    
    # ======================== 4. CRITICAL SUCCESS FACTORS ========================
    doc.add_heading('4. Critical Success Factors', level=1)
    csf = [
        ('1', 'Stable Test Environment', 'QA and Stage environments provisioned and configured with all services', 'DevOps Engineer'),
        ('2', 'Test Data Availability', 'Pre-populated database with tours, users, bookings for all roles', 'QA Engineers'),
        ('3', 'Third-Party Service Access', 'API keys, credentials, connectivity to Azure OpenAI, EPAM DIAL, OAuth', 'DevOps / Backend'),
        ('4', 'Timely Defect Resolution', 'Critical/Major defects resolved within SLA (S1: 24h, S2: 48h)', 'Development Team'),
        ('5', 'Automation Framework Ready', 'Java + TestNG + RestAssured + Selenium + Cucumber operational', 'Automation Engineer'),
        ('6', 'Clear Requirements', 'All user stories with defined acceptance criteria available', 'Product Owner'),
        ('7', 'CI/CD Pipeline Integration', 'Automated tests integrated into KubeRocketCI pipeline', 'DevOps Engineer'),
        ('8', 'Service Mocking Capability', 'WireMock stubs available for all external service dependencies', 'QA / Automation'),
    ]
    table = doc.add_table(rows=len(csf)+1, cols=4)
    table.style = 'Table Grid'
    headers = ['#', 'Success Factor', 'Description', 'Owner']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(csf, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_page_break()
    
    # ======================== 5. RISK ASSESSMENT ========================
    doc.add_heading('5. Risk Assessment', level=1)
    risks = [
        ('1', 'Tour capacity concurrency — overbooking', 'High', 'High', 'Critical',
         'Dedicated concurrency tests with parallel booking requests; verify database-level locking; load simulation with simultaneous users'),
        ('2', 'Automatic role assignment logic failure', 'Medium', 'High', 'High',
         'Test all email matching permutations; edge cases (case sensitivity, whitespace, special chars); verify RBAC reflects correct role'),
        ('3', 'OAuth provider dependency unreliability', 'Medium', 'High', 'High',
         'WireMock to simulate failures; test graceful degradation; validate fallback to standard login; test token expiration/refresh'),
        ('4', 'AI moderation service unavailability', 'Medium', 'High', 'High',
         'Test fallback to manual moderation queue; validate timeout handling; test retry mechanism; ensure feedback submission doesn\'t block'),
        ('5', 'Weekly scheduler execution reliability', 'Medium', 'Medium', 'Medium',
         'Test trigger accuracy; validate generation under load; test idempotency; verify email delivery'),
        ('6', 'Email verification expiry logic', 'Low', 'Medium', 'Medium',
         'Test expiration at boundary (15/30 min); test expired token rejection; test re-send flow; test clock skew'),
        ('7', 'Report aggregation correctness', 'Low', 'Medium', 'Medium',
         'Validate calculations against known data; test boundary values; verify CSV/Excel format'),
        ('8', 'Test environment instability', 'Medium', 'Medium', 'Medium',
         'Environment health monitoring; smoke test gates; maintain environment parity with production'),
        ('9', 'Incomplete test data', 'Low', 'Medium', 'Medium',
         'Comprehensive test data generators; seed scripts; data cleanup between test runs'),
        ('10', 'Security vulnerabilities in authentication', 'Low', 'Critical', 'High',
         'OWASP security test suite; brute-force protection; credential stuffing prevention; secure session handling'),
    ]
    table = doc.add_table(rows=len(risks)+1, cols=6)
    table.style = 'Table Grid'
    headers = ['#', 'Risk Description', 'Probability', 'Impact', 'Severity', 'Mitigation Strategy']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(risks, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_page_break()
    
    # ======================== 6. RESOURCES ========================
    doc.add_heading('6. Resources', level=1)
    
    doc.add_heading('6.1 Key Project Resources', level=2)
    resources = [
        ('1', 'QA Lead', '1', 'Test planning, coordination, reviews, risk management'),
        ('2', 'QA Engineer', '2', 'Manual testing, test case design, exploratory testing'),
        ('3', 'Automation Engineer', '1', 'Framework development, automated test creation, CI integration'),
        ('4', 'Backend Engineers', '2–3', 'Development, bug fixes, unit test support'),
        ('5', 'Frontend Engineers', '1–2', 'UI development, bug fixes'),
        ('6', 'DevOps Engineer', '1', 'Environment provisioning, CI/CD pipeline, monitoring'),
        ('7', 'Product Owner', '1', 'Requirements clarification, acceptance criteria validation'),
    ]
    table = doc.add_table(rows=len(resources)+1, cols=4)
    table.style = 'Table Grid'
    headers = ['#', 'Role', 'Count', 'Responsibility']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(resources, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    doc.add_heading('6.2 Test Team', level=2)
    team = [
        ('1', 'QA Engineer 1', 'Sr. QA Engineer', 'API testing (RestAssured), security testing, booking lifecycle, reporting'),
        ('2', 'QA Engineer 2', 'QA Engineer', 'UI testing (Selenium), authentication module, tour discovery, feedback'),
        ('3', 'Automation Engineer', 'Automation Lead', 'Framework architecture, BDD scenarios (Cucumber), CI/CD integration'),
    ]
    table = doc.add_table(rows=len(team)+1, cols=4)
    table.style = 'Table Grid'
    headers = ['#', 'Team Member', 'Role', 'Primary Responsibilities']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(team, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    doc.add_heading('6.3 Test Environment', level=2)
    envs = [
        ('Dev', 'Feature validation', 'Local/Docker, developer database, mocked external services'),
        ('QA', 'Integration testing', 'Kubernetes cluster, dedicated database, real service integrations'),
        ('Stage', 'Production simulation', 'Kubernetes cluster (production-mirror), full external service connectivity'),
        ('Prod', 'Live operations', 'Production cluster (smoke tests only post-deployment)'),
    ]
    table = doc.add_table(rows=len(envs)+1, cols=3)
    table.style = 'Table Grid'
    headers = ['Environment', 'Purpose', 'Configuration']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(envs, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    doc.add_paragraph('Environment Configuration Details:').runs[0].bold = True
    
    env_config = [
        ('Backend', 'Spring Boot on Kubernetes', 'Spring Boot on Kubernetes'),
        ('Database', 'MySQL/PostgreSQL (dedicated)', 'MySQL/PostgreSQL (production-mirror)'),
        ('AI Services', 'Azure OpenAI (sandbox key)', 'Azure OpenAI (stage key)'),
        ('Analytics', 'EPAM DIAL (test endpoint)', 'EPAM DIAL (stage endpoint)'),
        ('OAuth', 'Google/FB (test credentials)', 'Google/FB (stage credentials)'),
        ('CI/CD', 'KubeRocketCI', 'KubeRocketCI'),
        ('Mocking', 'WireMock (external stubs)', 'Disabled (real services)'),
    ]
    table = doc.add_table(rows=len(env_config)+1, cols=3)
    table.style = 'Table Grid'
    headers = ['Component', 'QA Environment', 'Stage Environment']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(env_config, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    doc.add_heading('6.3.1 Test Tools', level=3)
    tools = [
        ('1', 'Java', 'Programming language for test automation', 'JDK 17+'),
        ('2', 'TestNG', 'Test execution framework, parallel execution, data-driven testing', '7.x'),
        ('3', 'Selenium WebDriver', 'UI browser automation', '4.x'),
        ('4', 'RestAssured', 'REST API testing and validation', '5.x'),
        ('5', 'Cucumber', 'BDD framework for Gherkin-based test scenarios', '7.x'),
        ('6', 'Maven', 'Build management and dependency resolution', '3.9+'),
        ('7', 'Allure Report', 'Test execution reporting with dashboards', '2.x'),
        ('8', 'WireMock', 'External service mocking and stubbing', '3.x'),
        ('9', 'Docker', 'Test containers for database/service isolation', 'Latest'),
        ('10', 'Testcontainers', 'Programmatic Docker container management', '1.19+'),
        ('11', 'Git', 'Version control for test code', 'Latest'),
        ('12', 'JIRA', 'Bug tracking and test management', 'Cloud'),
        ('13', 'KubeRocketCI', 'CI/CD pipeline for automated test execution', 'Latest'),
        ('14', 'Postman', 'Exploratory API testing and collection sharing', 'Latest'),
        ('15', 'IntelliJ IDEA', 'IDE for test development', 'Latest'),
    ]
    table = doc.add_table(rows=len(tools)+1, cols=4)
    table.style = 'Table Grid'
    headers = ['#', 'Tool', 'Purpose', 'Version']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(tools, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_page_break()
    
    # ======================== 7. TEST DOCUMENTATION AND DELIVERABLES ========================
    doc.add_heading('7. Test Documentation and Deliverables', level=1)
    deliverables = [
        ('1', 'Test Plan', 'This document — overall testing strategy and approach', '.docx / .md', 'Before testing begins'),
        ('2', 'Test Cases', 'Detailed test cases per user story', 'TestNG + Cucumber .feature', 'Per sprint'),
        ('3', 'BDD Feature Files', 'Gherkin scenarios for all core user stories', '.feature (Cucumber)', 'Per sprint'),
        ('4', 'Test Execution Reports', 'Allure reports showing pass/fail/skip', 'HTML (Allure)', 'After each run'),
        ('5', 'Bug Reports', 'Defects with severity, steps, evidence', 'JIRA tickets', 'During testing'),
        ('6', 'Automation Framework', 'Complete test automation codebase', 'Java/Maven project', 'Continuously'),
        ('7', 'Test Data Scripts', 'Database seed scripts and generators', 'SQL / Java scripts', 'Per test cycle'),
        ('8', 'Traceability Matrix', 'US → test cases → execution results', 'Excel / JIRA', 'Per sprint'),
        ('9', 'Test Summary Report', 'Sprint-end summary', '.docx / Confluence', 'End of sprint'),
        ('10', 'Environment Config', 'Setup and teardown documentation', 'Wiki / README', 'Continuously'),
    ]
    table = doc.add_table(rows=len(deliverables)+1, cols=5)
    table.style = 'Table Grid'
    headers = ['#', 'Deliverable', 'Description', 'Format', 'Timing']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(deliverables, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_page_break()
    
    # ======================== 8. TEST STRATEGY ========================
    doc.add_heading('8. Test Strategy', level=1)
    
    doc.add_heading('8.1 Entry Criteria', level=2)
    entry = [
        ('1', 'User stories defined with complete acceptance criteria', 'Product Owner review'),
        ('2', 'Code deployed to QA environment and build is stable', 'CI/CD pipeline confirmation'),
        ('3', 'Test environment provisioned with required services', 'DevOps confirmation + Smoke pass'),
        ('4', 'Test data seeded in database', 'Automated seed script execution'),
        ('5', 'External service mocks configured (WireMock)', 'Automation Engineer confirmation'),
        ('6', 'API documentation available and up-to-date', 'Developer confirmation'),
        ('7', 'No blocking (S1) defects from previous sprint', 'JIRA dashboard review'),
        ('8', 'Automation framework updated for current sprint', 'Automation Engineer sign-off'),
        ('9', 'Access credentials available for all environments', 'DevOps confirmation'),
    ]
    table = doc.add_table(rows=len(entry)+1, cols=3)
    table.style = 'Table Grid'
    headers = ['#', 'Entry Criterion', 'Verification Method']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(entry, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    doc.add_heading('8.2 Test Methods', level=2)
    
    doc.add_heading('8.2.1 Manual Testing', level=3)
    manual = [
        ('Exploratory Testing', 'All modules', 'Session-based exploratory testing for edge cases, UI/UX issues, integration gaps'),
        ('Scenario-Based Testing', 'Booking, Feedback, Reporting', 'End-to-end user workflow validation following real-world journeys'),
        ('Security Testing', 'Authentication, RBAC', 'OWASP checklist verification, privilege escalation attempts, injection testing'),
        ('Accessibility Testing', 'CAPTCHA, Registration', 'WCAG 2.1 compliance verification for CAPTCHA alternatives'),
    ]
    table = doc.add_table(rows=len(manual)+1, cols=3)
    table.style = 'Table Grid'
    headers = ['Method', 'Application Area', 'Description']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(manual, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    doc.add_heading('8.2.2 Automated Testing', level=3)
    auto = [
        ('API Automation', 'Java + RestAssured + TestNG', 'All REST endpoints', 'Automated API contract validation, response codes, payload, error handling'),
        ('UI Automation', 'Java + Selenium + TestNG', 'Core user flows', 'Browser testing for critical journeys (registration, login, booking, feedback)'),
        ('BDD Scenarios', 'Cucumber + Java', 'All user stories', 'Gherkin acceptance test automation linked to acceptance criteria'),
        ('Integration Testing', 'RestAssured + WireMock + Testcontainers', 'External services', 'Mocked and real integration testing for AI, OAuth, Email, CAPTCHA'),
        ('Data-Driven Testing', 'TestNG DataProvider', 'Forms, Filters, Validation', 'Parameterized tests covering multiple data combinations'),
        ('Regression Suite', 'Full automation stack', 'All modules', 'Nightly execution of complete regression suite via CI pipeline'),
    ]
    table = doc.add_table(rows=len(auto)+1, cols=4)
    table.style = 'Table Grid'
    headers = ['Method', 'Tool Stack', 'Application Area', 'Description']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(auto, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    doc.add_heading('8.2.3 Automation Strategy', level=3)
    doc.add_paragraph('Framework Architecture:').runs[0].bold = True
    framework_text = """travel-agency-tests/
├── src/main/java/
│   ├── config/          # Configuration, environment properties
│   ├── api/             # API client wrappers (RestAssured)
│   ├── pages/           # Page Object Model (Selenium)
│   ├── models/          # POJO request/response models
│   ├── utils/           # Helpers, data generators, waiters
│   └── listeners/       # TestNG listeners, Allure attachments
├── src/test/java/
│   ├── api/             # API test classes
│   ├── ui/              # UI test classes
│   └── steps/           # Cucumber step definitions
├── src/test/resources/
│   ├── features/        # Cucumber .feature files
│   ├── testdata/        # Test data files (JSON, CSV)
│   └── suites/          # TestNG XML suite files
├── pom.xml              # Maven dependencies
├── docker-compose.yml   # Test containers setup
└── allure-results/      # Allure output"""
    
    p = doc.add_paragraph()
    run = p.add_run(framework_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    
    doc.add_paragraph()
    doc.add_paragraph('Key Automation Principles:').runs[0].bold = True
    principles = [
        'Page Object Model (POM) for all Selenium UI tests',
        'Builder Pattern for API request construction',
        'Data-Driven approach using TestNG DataProvider and external data files',
        'Environment-agnostic configuration via properties files',
        'Parallel execution using TestNG parallel suites',
        'Retry mechanism for flaky test handling (max 2 retries)',
        'Screenshot on failure for UI tests (attached to Allure report)',
        'API response logging for debugging (attached to Allure report)',
    ]
    for p_text in principles:
        doc.add_paragraph(p_text, style='List Number')
    
    doc.add_paragraph()
    
    doc.add_heading('8.3 Test Types', level=2)
    test_types = [
        ('1', 'Functional Testing', 'Verify each feature per acceptance criteria', 'RestAssured, Selenium, Cucumber', 'All 19 user stories'),
        ('2', 'Integration Testing', 'Verify module interactions and external services', 'RestAssured, WireMock, Testcontainers', 'API layer, external services, DB'),
        ('3', 'Security Testing', 'Validate RBAC, authentication, data protection', 'RestAssured, Manual OWASP', 'Auth, authz, data handling'),
        ('4', 'Regression Testing', 'Ensure changes don\'t break existing features', 'Full automation suite', 'All modules — nightly'),
        ('5', 'Smoke Testing', 'Quick validation of critical paths after deploy', 'TestNG smoke suite', 'Login, Tour, Book, API health'),
        ('6', 'API Contract Testing', 'Validate REST API contracts', 'RestAssured, JSON Schema', 'All 20+ REST endpoints'),
        ('7', 'Database Testing', 'Verify data integrity, constraints, migrations', 'Testcontainers, SQL assertions', 'All database tables'),
        ('8', 'Usability Testing', 'Validate user workflows are intuitive', 'Manual exploratory', 'Registration, Booking, CAPTCHA'),
        ('9', 'Compatibility Testing', 'Cross-browser functionality', 'Selenium Grid / Docker', 'Chrome, Firefox, Safari'),
        ('10', 'Performance Testing', 'Response times and concurrent load', 'JMeter / Gatling (stretch)', 'Booking concurrency, Search'),
    ]
    table = doc.add_table(rows=len(test_types)+1, cols=5)
    table.style = 'Table Grid'
    headers = ['#', 'Test Type', 'Objective', 'Tools', 'Scope']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(test_types, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_page_break()
    
    doc.add_heading('8.4 Test Levels', level=2)
    
    # 8.4.1 Smoke Test
    doc.add_heading('8.4.1 Smoke Test', level=3)
    doc.add_paragraph(
        'Objective: Verify the build is stable and core functionality works. Execute after every deployment to QA/Stage.'
    )
    doc.add_paragraph('Execution: Automated via CI pipeline — blocking gate for further testing.')
    doc.add_paragraph()
    
    smoke = [
        ('1', 'Application health endpoint responds 200', 'Infrastructure', 'P0'),
        ('2', 'User can register with valid data', 'Authentication', 'P0'),
        ('3', 'User can login with valid credentials', 'Authentication', 'P0'),
        ('4', 'Tour listing page loads with data', 'Tour Discovery', 'P0'),
        ('5', 'User can create a booking', 'Booking', 'P0'),
        ('6', 'User can submit feedback', 'Feedback', 'P0'),
        ('7', 'Admin dashboard loads', 'Admin', 'P0'),
        ('8', 'API authentication (token generation) works', 'Security', 'P0'),
        ('9', 'Database connectivity verified', 'Infrastructure', 'P0'),
        ('10', 'External service health checks pass', 'Integration', 'P0'),
    ]
    table = doc.add_table(rows=len(smoke)+1, cols=4)
    table.style = 'Table Grid'
    headers = ['#', 'Smoke Test Scenario', 'Module', 'Priority']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(smoke, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    doc.add_paragraph('Duration: ~5 minutes automated')
    doc.add_paragraph('Trigger: Every deployment to QA/Stage environment')
    
    doc.add_paragraph()
    
    # 8.4.2 Critical Path Test
    doc.add_heading('8.4.2 Critical Path Test', level=3)
    doc.add_paragraph(
        'Objective: Validate all primary user workflows end-to-end. Execute after successful Smoke test.'
    )
    doc.add_paragraph()
    
    critical = [
        ('1', 'Customer Registration + Login', 'Customer', 'Register → CAPTCHA → Email verify → Login → Verify role'),
        ('2', 'Tour Discovery + Booking', 'Customer', 'Login → Browse → Filter → View details → Book → Confirm'),
        ('3', 'Document Upload + Agent Confirmation', 'Customer + TA', 'Upload docs → TA views → TA confirms → Status = Confirmed'),
        ('4', 'Booking Cancellation (within deadline)', 'Customer', 'Login → View booking → Cancel (>10 days) → Verify cancellation'),
        ('5', 'Booking Cancellation (after deadline)', 'Customer', 'Login → Cancel (<10 days) → Verify fee enforcement'),
        ('6', 'Feedback + AI Moderation (Approved)', 'Customer', 'Submit feedback → AI moderates → Approved → Visible on tour page'),
        ('7', 'Feedback Flagged by AI', 'Customer', 'Submit inappropriate → AI flags → Hidden → User notified'),
        ('8', 'TA Booking Management', 'Travel Agent', 'Login → View bookings → Verify docs → Confirm → No further edits'),
        ('9', 'Admin Role Management', 'Admin', 'Add TA email → New user registers → Verify TA role assigned'),
        ('10', 'Admin Feedback Moderation', 'Admin', 'Open panel → Filter → Hide feedback → Verify removed from page'),
        ('11', 'Automated Report Generation', 'System', 'Trigger scheduler → Report generated → Email sent → CSV format'),
        ('12', 'AI Analytics', 'Admin', 'Upload report → Send to DIAL → Receive insights → Verify summary'),
        ('13', 'OAuth Social Login', 'Customer', 'Click "Login with Google" → Authenticate → Auto-link → Logged in'),
        ('14', 'Password Recovery', 'Customer', 'Forgot Password → Enter email → Code → Reset → Login'),
        ('15', 'RBAC Enforcement', 'All', 'Customer→admin endpoint = 403; TA→admin endpoint = 403'),
    ]
    table = doc.add_table(rows=len(critical)+1, cols=4)
    table.style = 'Table Grid'
    headers = ['#', 'Critical Path Scenario', 'User Role', 'Flow']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(critical, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    doc.add_paragraph('Duration: ~45 minutes automated, ~2 hours with manual validation')
    doc.add_paragraph('Trigger: After Smoke pass, daily in CI pipeline')
    
    doc.add_paragraph()
    
    # 8.4.3 Extended Test
    doc.add_heading('8.4.3 Extended Test', level=3)
    doc.add_paragraph(
        'Objective: Comprehensive coverage including edge cases, negative scenarios, boundary conditions, and non-functional validation.'
    )
    doc.add_paragraph()
    
    extended = [
        ('1', 'Registration Edge Cases', 'Duplicate email; Invalid format; Weak password; Empty fields; SQL injection; XSS; Max length'),
        ('2', 'Login Negative Cases', 'Wrong password (lockout); Non-existent user; Expired session; Concurrent logins; CAPTCHA fail'),
        ('3', 'Tour Filtering Boundary', 'No results; Single result; Maximum results; Filter combos; Empty submission'),
        ('4', 'Booking Concurrency', '2+ users booking last slot simultaneously; Only one succeeds; Race condition testing'),
        ('5', 'Document Upload Edge Cases', 'Oversized file; Invalid format; Multiple uploads; Missing mandatory; Corrupt file'),
        ('6', 'Feedback Validation', '1-star without comment (fail); 5-star without (pass); Max length; Special chars; Emoji'),
        ('7', 'AI Service Failures', 'Timeout; Unavailable; Malformed response; Manual moderation fallback activates'),
        ('8', 'Scheduler Edge Cases', 'Fires twice (idempotency); During heavy load; Zero data; Maximum data'),
        ('9', 'Security Deep Dive', 'JWT manipulation; Role escalation; Expired token reuse; CSRF; Header injection; Tampering'),
        ('10', 'Data Integrity', 'Status transitions (valid/invalid); Cascade delete; FK constraints; Transaction rollback'),
        ('11', 'OAuth Error Handling', 'Provider timeout; Invalid token; Revoked consent; No email; Email mismatch'),
        ('12', 'Profile Update', 'Email change (verification); Password change (current required); Rate limiting; Atomic update'),
        ('13', 'Admin Dashboard', 'Pagination 100+ users; Concurrent admin ops; Archive/Block transitions; Show/hide archived'),
        ('14', 'Report Accuracy', 'Calculations vs known data; Cross-reference performance with bookings; Revenue calcs'),
    ]
    table = doc.add_table(rows=len(extended)+1, cols=3)
    table.style = 'Table Grid'
    headers = ['#', 'Extended Test Area', 'Test Scenarios']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(extended, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    doc.add_paragraph('Duration: ~4–6 hours automated + manual exploratory sessions')
    doc.add_paragraph('Trigger: Nightly regression, pre-release')
    
    doc.add_page_break()
    
    # 8.5 Bug and Documentation Tracking
    doc.add_heading('8.5 Bug and Documentation Tracking', level=2)
    doc.add_paragraph('Bug Tracking Tool: JIRA')
    doc.add_paragraph()
    doc.add_paragraph('Defect Management Process:').runs[0].bold = True
    process_steps = [
        'Defect discovered during testing (automated or manual)',
        'QA Engineer logs bug in JIRA with mandatory fields',
        'Bug triaged by QA Lead (within 4 hours)',
        'Assigned to developer based on module ownership',
        'Developer fixes and moves to "Ready for Retest"',
        'QA Engineer retests and closes or reopens',
    ]
    for step in process_steps:
        doc.add_paragraph(step, style='List Number')
    
    doc.add_paragraph()
    doc.add_paragraph('Bug Report Template:').runs[0].bold = True
    bug_fields = [
        ('Title', 'Concise description of the defect'),
        ('Severity', 'S1 / S2 / S3 / S4'),
        ('Priority', 'P1 / P2 / P3'),
        ('Environment', 'Dev / QA / Stage / Prod'),
        ('Module', 'Authentication / Tours / Booking / Feedback / Reporting / Admin'),
        ('User Story', 'Related US number'),
        ('Steps to Reproduce', 'Numbered steps to reproduce'),
        ('Expected Result', 'What should happen'),
        ('Actual Result', 'What actually happened'),
        ('Evidence', 'Screenshots, API response logs, Allure report link'),
        ('Assignee', 'Developer / Team'),
    ]
    table = doc.add_table(rows=len(bug_fields)+1, cols=2)
    table.style = 'Table Grid'
    headers = ['Field', 'Description']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(bug_fields, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    
    # 8.5.1 Bug Severity Definitions
    doc.add_heading('8.5.1 Bug Severity Definitions', level=3)
    severities = [
        ('S1', 'Critical / Blocker', 'System crash, data loss, security breach, core functionality broken', '24 hours',
         'App won\'t start; Overbooking occurs; Unauthorized admin access; Data corruption'),
        ('S2', 'Major', 'Core feature broken but workaround exists; significant functionality loss', '48 hours',
         'Cannot complete booking; AI moderation fails without fallback; Wrong report calculations; RBAC bypass'),
        ('S3', 'Medium', 'Feature works with noticeable defects; non-critical functionality affected', 'Next sprint',
         'Filter wrong count; Email template broken; Photo upload fails; Pagination incorrect'),
        ('S4', 'Minor / Cosmetic', 'Minor visual defect, typo; no functional impact', 'Backlog',
         'Tooltip typo; Alignment issue; Console warning; Minor spacing'),
    ]
    table = doc.add_table(rows=len(severities)+1, cols=5)
    table.style = 'Table Grid'
    headers = ['Severity', 'Name', 'Definition', 'Resolution SLA', 'Examples']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(severities, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_page_break()
    
    # ======================== 9. TESTING SCHEDULE ========================
    doc.add_heading('9. Testing Schedule', level=1)
    schedule = [
        ('1', 'Test Planning', 'Test plan creation, framework setup, env provisioning', 'Sprint Start', 'Sprint Day 2', 'Requirements finalized'),
        ('2', 'Test Design', 'Test case writing, BDD scenarios, data preparation', 'Sprint Day 2', 'Sprint Day 4', 'Test plan approved'),
        ('3', 'Environment Setup', 'QA env deployment, mock config, data seeding', 'Sprint Day 2', 'Sprint Day 3', 'DevOps availability'),
        ('4', 'Smoke Testing', 'Deploy → Smoke suite → Go/No-Go', 'Every Deploy', '+ 30 min', 'Successful build'),
        ('5', 'Functional Testing (API)', 'API automation, contract validation', 'Sprint Day 4', 'Sprint Day 7', 'Build in QA'),
        ('6', 'Functional Testing (UI)', 'UI automation + manual testing', 'Sprint Day 5', 'Sprint Day 8', 'Build in QA'),
        ('7', 'Integration Testing', 'External service validation, AI testing', 'Sprint Day 6', 'Sprint Day 8', 'Services accessible'),
        ('8', 'Security Testing', 'OWASP checklist, RBAC validation', 'Sprint Day 7', 'Sprint Day 9', 'Feature-complete build'),
        ('9', 'Regression Testing', 'Full regression suite (nightly)', 'Nightly', 'Nightly', 'Suite updated'),
        ('10', 'Bug Fix Verification', 'Retest resolved defects', 'Ongoing', 'Sprint End', 'Developer fix'),
        ('11', 'UAT Support', 'Stakeholder acceptance testing', 'Sprint Day 9', 'Sprint Day 10', 'S1/S2 bugs fixed'),
        ('12', 'Test Reporting', 'Summary, metrics, release readiness', 'Sprint Day 10', 'Sprint End', 'All testing complete'),
    ]
    table = doc.add_table(rows=len(schedule)+1, cols=6)
    table.style = 'Table Grid'
    headers = ['#', 'Phase', 'Activities', 'Start', 'End', 'Dependencies']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(schedule, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    doc.add_paragraph('Sprint Cadence: 2-week sprints')
    doc.add_paragraph('Nightly Regression: Automated full suite — results reviewed each morning')
    doc.add_paragraph('Smoke Tests: On every deployment (automated, pipeline-blocking)')
    
    doc.add_page_break()
    
    # ======================== APPENDIX A ========================
    doc.add_heading('Appendix A: User Story to Test Coverage Mapping', level=1)
    mapping = [
        ('US_1 Registration', 'Auth', '✓', '✓', '✓', 'API + UI'),
        ('US_2 Login', 'Auth', '✓', '✓', '✓', 'API + UI'),
        ('US_3 Role Assignment', 'Auth', '—', '✓', '✓', 'API'),
        ('US_4 Select Tours', 'Tours', '✓', '✓', '✓', 'API + UI'),
        ('US_5 Tour Details', 'Tours', '—', '✓', '✓', 'API + UI'),
        ('US_6 Tour Booking', 'Booking', '✓', '✓', '✓', 'API + UI'),
        ('US_7 Document Upload', 'Booking', '—', '✓', '✓', 'API'),
        ('US_8 TA Booking Mgmt', 'Booking', '—', '✓', '✓', 'API'),
        ('US_9 Feedback', 'Feedback', '✓', '✓', '✓', 'API + UI'),
        ('US_10 Reports', 'Reporting', '—', '✓', '✓', 'API'),
        ('US_11 Moderation', 'Admin', '—', '✓', '✓', 'API + UI'),
        ('US_12 Update Profile', 'Auth', '—', '—', '✓', 'API'),
        ('US_13 Password Recovery', 'Auth', '—', '✓', '✓', 'API + UI'),
        ('US_14 CAPTCHA', 'Auth', '✓', '✓', '✓', 'API'),
        ('US_15 Admin Dashboard', 'Admin', '✓', '✓', '✓', 'API + UI'),
        ('US_16 Social Login', 'Auth', '—', '✓', '✓', 'API'),
        ('US_17 Secure Registration', 'Auth', '—', '✓', '✓', 'API'),
        ('US_AI_01 AI Moderation', 'Feedback', '—', '✓', '✓', 'API'),
        ('US_AI_02 AI Analytics', 'Reporting', '—', '✓', '✓', 'API'),
    ]
    table = doc.add_table(rows=len(mapping)+1, cols=6)
    table.style = 'Table Grid'
    headers = ['User Story', 'Module', 'Smoke', 'Critical Path', 'Extended', 'Automation']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(mapping, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_page_break()
    
    # ======================== APPENDIX B ========================
    doc.add_heading('Appendix B: Test Environment Access', level=1)
    env_access = [
        ('Application', 'https://qa.travel-agency.internal', '[Secrets vault]'),
        ('Database', 'qa-db.travel-agency.internal:5432', '[Secrets vault]'),
        ('WireMock', 'https://qa-mock.travel-agency.internal', 'N/A'),
        ('Allure Reports', 'https://qa-reports.travel-agency.internal', 'Team access'),
        ('JIRA', 'https://company.atlassian.net', 'Team accounts'),
        ('CI/CD', 'KubeRocketCI dashboard', 'Team accounts'),
    ]
    table = doc.add_table(rows=len(env_access)+1, cols=3)
    table.style = 'Table Grid'
    headers = ['Service', 'QA URL', 'Credentials']
    for i, h in enumerate(headers):
        table.rows[0].cells[i].text = h
        table.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        set_cell_shading(table.rows[0].cells[i], '1F3A5F')
        table.rows[0].cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r, row in enumerate(env_access, 1):
        for c, val in enumerate(row):
            table.rows[r].cells[c].text = val
    
    doc.add_paragraph()
    doc.add_paragraph()
    
    # Footer
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('— End of Document —')
    run.italic = True
    run.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
    
    # Save
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outputs', 'test-plan.docx')
    doc.save(output_path)
    print(f"✅ Test Plan generated successfully: {output_path}")
    print(f"   Pages (estimated): ~30+ pages")
    print(f"   Sections: 9 major sections + 2 appendices")
    print(f"   Tables: 25+ formatted tables")
    return output_path

if __name__ == '__main__':
    create_test_plan()
