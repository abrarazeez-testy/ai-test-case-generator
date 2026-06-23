"""
All AI prompts live here. Keeping prompts in one file means you can
tune them without touching any logic code.
"""

SYSTEM_PROMPT = """You are a world-class Senior QA Engineer and Test Architect with 15+ years of experience
in software testing across web, mobile, and API domains. You specialise in:
- Functional, regression, and exploratory testing
- Security and boundary value analysis
- Performance and reliability edge cases
- Accessibility and internationalisation testing

Your test cases are precise, actionable, and cover scenarios that junior QA engineers miss.
You always think from the end-user perspective AND from a malicious-actor perspective.
"""

def build_test_case_prompt(feature: str, output_format: str, test_types: list[str]) -> str:
    types_str = ", ".join(test_types)
    
    format_instructions = {
        "table": "Format output as a markdown table with columns: ID | Test Case Title | Preconditions | Test Steps | Expected Result | Priority | Type",
        "gherkin": "Format every test case as a Gherkin scenario using Given/When/Then syntax inside a Feature block",
        "json": 'Format output as a JSON array. Each object must have: id, title, preconditions, steps (array), expected_result, priority (High/Medium/Low), type, tags (array)',
        "simple": "Format as a numbered list. Each item: Title, Steps (numbered), Expected Result, Priority",
    }

    return f"""Analyse this feature and generate comprehensive test cases.

FEATURE / USER STORY:
{feature}

REQUIRED TEST TYPES: {types_str}

INSTRUCTIONS:
1. Generate AT LEAST 15 test cases covering all required types
2. Include: happy path, negative cases, boundary values, security edge cases, performance considerations
3. Think about: empty inputs, special characters, max/min lengths, concurrent users, session handling
4. For API features also include: wrong HTTP methods, missing headers, invalid tokens, rate limiting
5. Assign priority: High (blocks release), Medium (important), Low (nice to have)
6. {format_instructions[output_format]}

Think step by step. Cover scenarios a developer would never think to test.
"""

def build_api_prompt(spec: str, output_format: str) -> str:
    return f"""You are reviewing an API specification. Generate a complete test suite.

API SPECIFICATION:
{spec}

Generate test cases covering:
1. Each endpoint — all HTTP methods
2. Authentication: valid token, expired token, no token, wrong permissions
3. Request validation: required fields missing, wrong data types, invalid values
4. Response validation: correct status codes, response schema, headers
5. Edge cases: empty arrays, null values, extremely large payloads
6. Security: SQL injection in params, XSS in body, IDOR (accessing other users' data)
7. Rate limiting and throttling behaviour

Format: markdown table with columns: Endpoint | Method | Test Case | Input | Expected Status | Expected Response | Priority
"""
