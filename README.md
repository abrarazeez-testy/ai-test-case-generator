<<<<<<< HEAD
# 🤖 AI Test Case Generator

> Generate professional, comprehensive test cases from a feature description in seconds — powered by GPT-4 or Claude.

Built by [Abrar Azeez](https://www.linkedin.com/in/abrarazeez/) as part of my AI-enhanced QA engineering toolkit.

---

## ✨ What it does

Paste in a user story or API spec → get a complete test suite covering:
- ✅ Happy path scenarios
- ❌ Negative and error cases  
- 🔒 Security edge cases (SQL injection, XSS, IDOR, prompt injection)
- 📏 Boundary value analysis
- ♿ Usability and accessibility considerations
- ⚡ Performance edge cases

**Output formats:** Markdown table, Gherkin BDD, JSON, or plain numbered list.

---

## 🚀 Quick start

### 1. Clone and install

```bash
git clone https://github.com/yourusername/ai-test-case-generator
cd ai-test-case-generator
pip install -r requirements.txt
```

### 2. Add your API key

```bash
cp .env.example .env
# Open .env and paste your OpenAI or Anthropic API key
```

### 3. Generate test cases

```bash
# From a feature description (inline)
python -m src.cli generate --feature "User can reset password via email link" --format table

# From a file
python -m src.cli generate --file examples/login_feature.txt --format gherkin

# API testing mode
python -m src.cli generate --file examples/payment_api.txt --mode api --format table

# Interactive mode (guided prompts)
python -m src.cli interactive

# Use Claude instead of GPT
python -m src.cli generate --feature "Shopping cart checkout" --provider anthropic --format json
```

---

## 📋 Example output

**Input:**
> User can log in with email and password. Account locks after 5 failed attempts.

**Output (table format):**

| ID | Test Case | Preconditions | Steps | Expected Result | Priority | Type |
|---|---|---|---|---|---|---|
| TC001 | Successful login with valid credentials | User registered | 1. Go to /login 2. Enter valid email 3. Enter valid password 4. Click Login | Redirected to dashboard, session created | High | Functional |
| TC002 | Login fails with wrong password | User registered | 1. Enter valid email 2. Enter wrong password 3. Click Login | Error: "Invalid credentials". Password field cleared | High | Negative |
| TC003 | Account locks after 5 failed attempts | User registered | 1. Attempt login with wrong password 5 times | Account locked. Message shown. Email notification sent | High | Security |
| TC004 | SQL injection in email field | - | 1. Enter `admin'--` as email | No login. No DB error exposed in response | High | Security |
| ... | ... | ... | ... | ... | ... | ... |

---

## 🛠 Options

| Flag | Description | Default |
|---|---|---|
| `--feature` | Feature text inline | - |
| `--file` | Path to .txt file | - |
| `--format` | `table`, `gherkin`, `json`, `simple` | `table` |
| `--types` | Test types to include | `functional,negative,boundary,security` |
| `--provider` | `openai` or `anthropic` | `openai` |
| `--model` | Model name | `gpt-4o-mini` |
| `--mode` | `feature` or `api` | `feature` |
| `--no-save` | Don't save output to file | Saves by default |

---

## 🧪 Run the tests

```bash
pytest tests/ -v
```

---

## 📂 Project structure

```
ai-test-case-generator/
├── src/
│   ├── cli.py          # CLI entry point (Click)
│   ├── generator.py    # OpenAI + Anthropic API calls
│   ├── prompts.py      # All prompt templates
│   └── formatter.py    # Output formatting and file saving
├── tests/
│   └── test_generator.py
├── examples/
│   ├── login_feature.txt
│   └── payment_api.txt
├── output/             # Generated test cases saved here
├── .env.example
└── requirements.txt
```

---

## 💡 Part of my AI-QA toolkit

This tool is part of my public portfolio demonstrating AI-enhanced QA engineering:

- 🔗 [Playwright AI-Enhanced Framework](https://github.com/yourusername/playwright-ai-framework) *(coming soon)*
- 🔗 [LLM Quality Evaluation Framework](https://github.com/yourusername/llm-eval-framework) *(coming soon)*
- 📝 [LinkedIn: AI in QA articles](https://linkedin.com/in/yourprofile)

---

## 📄 Licence

MIT — use it, fork it, improve it.
=======
# ai-test-case-generator
>>>>>>> 0961e03 (Initial commit)
