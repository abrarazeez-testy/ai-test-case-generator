"""
Tests for the generator — yes, we test our test generator!
These run without an API key by mocking the AI calls.
"""

import pytest
from unittest.mock import patch, MagicMock
from src.generator import TestCaseGenerator
from src.formatter import get_summary_stats, save_output
from src.prompts import build_test_case_prompt, build_api_prompt


class TestPromptBuilder:
    def test_feature_prompt_contains_feature_text(self):
        prompt = build_test_case_prompt("User login feature", "table", ["functional", "negative"])
        assert "User login feature" in prompt
        assert "functional" in prompt.lower()
        assert "negative" in prompt.lower()

    def test_api_prompt_contains_spec(self):
        prompt = build_api_prompt("POST /api/payments", "table")
        assert "POST /api/payments" in prompt
        assert "authentication" in prompt.lower()

    def test_all_formats_produce_valid_prompts(self):
        for fmt in ["table", "gherkin", "json", "simple"]:
            prompt = build_test_case_prompt("Login", fmt, ["functional"])
            assert len(prompt) > 50
            assert "Login" in prompt


class TestGenerator:
    @patch("src.generator.TestCaseGenerator._call_openai")
    def test_generate_calls_openai_by_default(self, mock_call):
        mock_call.return_value = "| TC001 | Valid login | ... | Pass | High | Functional |"
        gen = TestCaseGenerator(provider="openai")
        result = gen.generate("User login", "table")
        assert mock_call.called
        assert result is not None

    @patch("src.generator.TestCaseGenerator._call_anthropic")
    def test_generate_calls_anthropic_when_set(self, mock_call):
        mock_call.return_value = "Scenario: Valid login"
        gen = TestCaseGenerator(provider="anthropic")
        result = gen.generate("User login", "gherkin")
        assert mock_call.called

    def test_invalid_provider_raises_error(self):
        gen = TestCaseGenerator(provider="unknown_provider")
        with pytest.raises(ValueError, match="Unknown provider"):
            gen._get_client()


class TestFormatter:
    def test_table_stats_counts_rows(self):
        content = """
| ID | Title | Steps | Expected | Priority | Type |
|---|---|---|---|---|---|
| TC001 | Valid login | Step 1 | Success | High | Functional |
| TC002 | Wrong password | Step 1 | Error shown | High | Negative |
| TC003 | Empty email | Step 1 | Validation error | Medium | Negative |
"""
        stats = get_summary_stats(content, "table")
        assert stats["total_cases"] == 3
        assert stats["high_priority"] == 2
        assert stats["medium_priority"] == 1

    def test_gherkin_stats_counts_scenarios(self):
        content = """
Feature: Login
  Scenario: Valid login
    Given I am on the login page
  Scenario: Invalid password
    Given I am on the login page
"""
        stats = get_summary_stats(content, "gherkin")
        assert stats["total_cases"] == 2

    def test_save_creates_file(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        filepath = save_output("# Test Cases\n\nSome content", "login_feature", "table")
        import os
        assert os.path.exists(filepath)
        with open(filepath) as f:
            content = f.read()
        assert "Test Cases" in content
        assert "login_feature" in filepath
