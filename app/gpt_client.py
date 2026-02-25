from __future__ import annotations
import os
import requests
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class GPTUsage:
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None

class GPTError(Exception):
    pass

def generate_solution(
    *,
    problem_title: str,
    difficulty: str,
    html_content: str,
    examples: str | None,
    language: str,
    model: str,
) -> tuple[str, str, GPTUsage]:
    """
    Local model via Ollama (free).
    Requires Ollama running on http://localhost:11434
    """

    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
    model_name = os.getenv("OLLAMA_MODEL", model or "qwen2.5-coder:3b")

    system = (
        "You are a strict competitive-programming assistant. "
        "Write correct, efficient solutions. "
        "Return output as: (1) a complete Python solution code block, "
        "(2) a concise explanation in markdown. "
        "Do not include anything else."
    )

    user = f"""Problem: {problem_title} (Difficulty: {difficulty})
Language: {language}

LeetCode HTML statement:
{html_content}

Example testcases (may be empty):
{examples or ""}

Requirements:
- Provide a correct Python 3 solution using class Solution with required method.
- Use optimal time/space approach.
- Include necessary imports.
- Keep explanation short and clear.
"""

    payload = {
        "model": model_name,
        "prompt": f"SYSTEM:\n{system}\n\nUSER:\n{user}\n",
        "stream": False,
        "options": {
            "temperature": 0.2
        }
    }

    try:
        r = requests.post(f"{ollama_url}/api/generate", json=payload, timeout=120)
        if r.status_code != 200:
            raise GPTError(f"Ollama error HTTP {r.status_code}: {r.text[:300]}")
        data = r.json()
        text = (data.get("response") or "").strip()
        return text, model_name, GPTUsage()
    except requests.exceptions.ConnectionError as e:
        raise GPTError(
            "Cannot connect to Ollama. Make sure Ollama is installed and running.\n"
            "Try: `ollama serve` (or just open Ollama app) and retry."
        ) from e