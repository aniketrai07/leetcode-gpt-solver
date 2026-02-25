from __future__ import annotations
import re

CODE_BLOCK_RE = re.compile(r"```(?:python)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)

def extract_code_and_explanation(text: str) -> tuple[str, str]:
    text = (text or "").strip()

    # Try fenced block first
    m = CODE_BLOCK_RE.search(text)
    if m:
        code = m.group(1).strip()
        explanation = (text[:m.start()] + text[m.end():]).strip()
        return code, explanation

    # If no fenced block but contains class Solution, treat whole text as code
    if "class Solution" in text:
        return text, ""

    # If contains public class Solution (Java)
    if "public class Solution" in text:
        return text, ""

    # If contains C++ style class
    if "class Solution" in text and "#include" in text:
        return text, ""

    # Otherwise return empty code but keep explanation
    return "", text

def basic_safety_checks(code: str) -> list[str]:
    banned = [
        "import os",
        "import subprocess",
        "import socket",
        "import requests",
        "open(",
        "__import__",
        "eval(",
        "exec(",
    ]
    issues = []
    lower = (code or "").lower()
    for b in banned:
        if b in lower:
            issues.append(f"Blocked token detected: {b}")
    return issues
