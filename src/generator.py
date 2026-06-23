"""
Core generation logic. Handles OpenAI, Anthropic (Claude), Google Gemini, Groq, and Ollama.
Swapping providers is one config change — no logic changes needed.
"""

import os
from dotenv import load_dotenv
from src.prompts import build_test_case_prompt, build_api_prompt, SYSTEM_PROMPT

load_dotenv()


class TestCaseGenerator:
    def __init__(self, provider: str = None, model: str = None):
        self.provider = provider or os.getenv("DEFAULT_AI_PROVIDER", "openai")
        # model=None means each _call_* method will use its own sensible default
        self.model = model or os.getenv("DEFAULT_MODEL")
        self._client = None

    def _get_client(self):
        """Lazy-initialise the API client — only create when first needed."""
        if self._client:
            return self._client

        if self.provider == "openai":
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not set. Copy .env.example to .env and add your key.")
            self._client = OpenAI(api_key=api_key)

        elif self.provider == "anthropic":
            import anthropic
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key.")
            self._client = anthropic.Anthropic(api_key=api_key)

        elif self.provider == "gemini":
            from google import genai
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("GOOGLE_API_KEY not set. Add it to your .env file.")
            self._client = genai.Client(api_key=api_key)

        elif self.provider == "groq":
            from openai import OpenAI
            api_key = os.getenv("GROQ_API_KEY")
            if not api_key:
                raise ValueError("GROQ_API_KEY not set. Sign up free at console.groq.com and add it to .env.")
            self._client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")

        elif self.provider == "ollama":
            from openai import OpenAI
            # Ollama runs locally — no API key needed
            self._client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")

        else:
            raise ValueError(f"Unknown provider: {self.provider}. Use 'openai', 'anthropic', 'gemini', 'groq', or 'ollama'.")

        return self._client

    def generate(
        self,
        feature: str,
        output_format: str = "table",
        test_types: list[str] = None,
        mode: str = "feature",
    ) -> str:
        """
        Main generation method.
        
        Args:
            feature: The feature description or API spec to generate tests for
            output_format: 'table', 'gherkin', 'json', or 'simple'
            test_types: List of test types to include
            mode: 'feature' for user stories, 'api' for API specs
        
        Returns:
            Generated test cases as a string
        """
        if test_types is None:
            test_types = ["functional", "negative", "boundary", "security", "usability"]

        if mode == "api":
            prompt = build_api_prompt(feature, output_format)
        else:
            prompt = build_test_case_prompt(feature, output_format, test_types)

        if self.provider == "openai":
            return self._call_openai(prompt)
        elif self.provider == "anthropic":
            return self._call_anthropic(prompt)
        elif self.provider == "gemini":
            return self._call_gemini(prompt)
        elif self.provider in ("groq", "ollama"):
            return self._call_openai_compatible(prompt)

    def _call_openai(self, prompt: str) -> str:
        client = self._get_client()
        response = client.chat.completions.create(
            model=self.model or "gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,   # Lower = more consistent, structured output
            max_tokens=4000,
        )
        return response.choices[0].message.content

    def _call_anthropic(self, prompt: str) -> str:
        client = self._get_client()
        response = client.messages.create(
            model=self.model or "claude-3-5-haiku-20241022",
            max_tokens=4000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    def _call_gemini(self, prompt: str) -> str:
        from google import genai
        client = self._get_client()
        response = client.models.generate_content(
            model=self.model or "gemini-2.0-flash",
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.3,
                max_output_tokens=4000,
            ),
        )
        return response.text

    def _call_openai_compatible(self, prompt: str) -> str:
        """Shared method for any OpenAI-compatible endpoint (Groq, Ollama, etc.)."""
        # Default models per provider
        default_models = {
            "groq": "llama-3.3-70b-versatile",
            "ollama": "llama3.2",
        }
        client = self._get_client()
        response = client.chat.completions.create(
            model=self.model or default_models.get(self.provider, "llama3.2"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=4000,
        )
        return response.choices[0].message.content

