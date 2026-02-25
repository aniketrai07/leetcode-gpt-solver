from __future__ import annotations
from datetime import datetime
from typing import Any
from markdown_it import MarkdownIt

from .leetcode_client import fetch_problem
from .gpt_client import generate_solution
from .validators import extract_code_and_explanation, basic_safety_checks
from .sandbox import run_user_tests

md = MarkdownIt()

def render_markdown(md_text: str) -> str:
    return md.render(md_text or "")

def solve_problem(
    *,
    slug: str,
    language: str,
    model: str,
    user_tests: str | None,
) -> dict[str, Any]:
    q = fetch_problem(slug)

    title = q.get("title") or slug
    difficulty = q.get("difficulty") or "Unknown"
    content = q.get("content") or ""
    examples = q.get("exampleTestcases")

    raw_text, used_model, usage = generate_solution(
        problem_title=title,
        difficulty=difficulty,
        html_content=content,
        examples=examples,
        language=language,
        model=model,
    )

    code, explanation = extract_code_and_explanation(raw_text)
    issues = basic_safety_checks(code)

    test_ok = None
    test_output = None
    if user_tests and code and not issues:
        tr = run_user_tests(code, user_tests)
        test_ok = tr.ok
        test_output = tr.output

    return {
        "slug": slug,
        "title": title,
        "difficulty": difficulty,
        "content_html": content,
        "examples": examples,
        "raw_text": raw_text,
        "code": code,
        "explanation_md": explanation,
        "explanation_html": render_markdown(explanation),
        "safety_issues": issues,
        "test_ok": test_ok,
        "test_output": test_output,
        "model": used_model,
        "usage": usage,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
