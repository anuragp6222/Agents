/**
 * Skills Module
 * 
 * Reusable skills/functions for the agents.
 */

const fs = require('fs-extra');
const path = require('path');

/**
 * Parse Postman Collection
 */
function parseCollection(collection) {
    const items = [];
    
    function extractItems(itemsArray, parentPath = '') {
        for (const item of itemsArray) {
            if (item.item) {
                // It's a folder
                extractItems(item.item, `${parentPath}${item.name}/`);
            } else {
                // It's a request
                items.push({
                    name: item.name,
                    path: parentPath,
                    fullPath: `${parentPath}${item.name}`,
                    request: item.request,
                    events: item.event
                });
            }
        }
    }
    
    if (collection.item) {
        extractItems(collection.item);
    }
    
    return items;
}

/**
 * Parse OpenAPI Spec
 */
function parseOpenApiSpec(spec) {
    const endpoints = [];
    
    if (!spec.paths) return endpoints;
    
    for (const [path, methods] of Object.entries(spec.paths)) {
        for (const [method, details] of Object.entries(methods)) {
            if (['get', 'post', 'put', 'delete', 'patch'].includes(method)) {
                endpoints.push({
                    path,
                    method: method.toUpperCase(),
                    summary: details.summary,
                    parameters: details.parameters || [],
                    requestBody: details.requestBody,
                    responses: details.responses,
                    security: details.security
                });
            }
        }
    }
    
    return endpoints;
}

/**
 * Extract Test Case ID from name
 */
function extractTestCaseId(name) {
    const match = name.match(/TC_US\d+_\d+/);
    return match ? match[0] : null;
}

/**
 * Categorize status code
 */
function categorizeStatusCode(code) {
    if (code >= 200 && code < 300) return 'SUCCESS';
    if (code >= 300 && code < 400) return 'REDIRECT';
    if (code >= 400 && code < 500) return 'CLIENT_ERROR';
    if (code >= 500) return 'SERVER_ERROR';
    return 'UNKNOWN';
}

/**
 * Compare expected vs actual behavior
 */
function compareBehavior(expected, actual) {
    const expectedCategory = categorizeStatusCode(expected);
    const actualCategory = categorizeStatusCode(actual);
    
    if (expected === actual) {
        return { match: true, type: 'EXACT_MATCH' };
    }
    
    if (expectedCategory === actualCategory) {
        return { match: false, type: 'SAME_CATEGORY', severity: 'LOW' };
    }
    
    // Server error when client error expected
    if (expectedCategory === 'CLIENT_ERROR' && actualCategory === 'SERVER_ERROR') {
        return { match: false, type: 'SERVER_CRASH', severity: 'HIGH' };
    }
    
    // Success when error expected
    if (expectedCategory === 'CLIENT_ERROR' && actualCategory === 'SUCCESS') {
        return { match: false, type: 'MISSING_VALIDATION', severity: 'MEDIUM' };
    }
    
    return { match: false, type: 'MISMATCH', severity: 'MEDIUM' };
}

/**
 * Find matching API endpoint
 */
function findMatchingEndpoint(url, method, endpoints) {
    const cleanUrl = url.replace(/https?:\/\/[^\/]+/, '').split('?')[0];
    
    for (const endpoint of endpoints) {
        // Convert path params to regex
        const pattern = endpoint.path.replace(/\{[^}]+\}/g, '[^/]+');
        const regex = new RegExp(`^${pattern}$`);
        
        if (regex.test(cleanUrl) && endpoint.method === method) {
            return endpoint;
        }
    }
    
    return null;
}

/**
 * Validate against API spec
 */
function validateAgainstSpec(failure, endpoint) {
    const validations = [];
    
    if (!endpoint) {
        validations.push({
            type: 'NO_ENDPOINT_FOUND',
            message: 'Could not find matching endpoint in API spec'
        });
        return validations;
    }
    
    // Check if actual response is documented
    const actualCode = failure.actualStatus?.toString();
    if (endpoint.responses && !endpoint.responses[actualCode]) {
        validations.push({
            type: 'UNDOCUMENTED_RESPONSE',
            message: `Response ${actualCode} is not documented in API spec`,
            documented: Object.keys(endpoint.responses)
        });
    }
    
    return validations;
}

/**
 * Generate fix suggestion
 */
function generateFixSuggestion(failure, comparison) {
    switch (comparison.type) {
        case 'SERVER_CRASH':
            return {
                target: 'DEVELOPER',
                suggestion: 'Add input validation to return 400 Bad Request instead of 500 Internal Server Error',
                priority: 'HIGH'
            };
        
        case 'MISSING_VALIDATION':
            return {
                target: 'DEVELOPER',
                suggestion: 'Add validation to reject invalid input values',
                priority: 'MEDIUM'
            };
        
        case 'SAME_CATEGORY':
            return {
                target: 'QA',
                suggestion: 'Consider updating test assertion to accept both status codes',
                priority: 'LOW'
            };
        
        default:
            return {
                target: 'REVIEW',
                suggestion: 'Manual review required to determine root cause',
                priority: 'MEDIUM'
            };
    }
}

module.exports = {
    parseCollection,
    parseOpenApiSpec,
    extractTestCaseId,
    categorizeStatusCode,
    compareBehavior,
    findMatchingEndpoint,
    validateAgainstSpec,
    generateFixSuggestion
};
