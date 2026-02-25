from __future__ import annotations
import requests
from typing import Any

LEETCODE_GRAPHQL = "https://leetcode.com/graphql/"

_QUERY = """
query questionData($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionId
    title
    titleSlug
    content
    difficulty
    likes
    dislikes
    topicTags { name slug }
    exampleTestcases
    codeSnippets { lang langSlug code }
  }
}
"""

class LeetCodeError(Exception):
    pass


def fetch_problem(slug: str, timeout: int = 25) -> dict[str, Any]:
    slug = (slug or "").strip()
    if not slug:
        raise LeetCodeError("Missing slug.")

    s = requests.Session()

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Origin": "https://leetcode.com",
        "Referer": f"https://leetcode.com/problems/{slug}/",
        "Accept-Language": "en-US,en;q=0.9",
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        ),
    }

    payload = {"query": _QUERY, "variables": {"titleSlug": slug}}

    r = s.post(LEETCODE_GRAPHQL, json=payload, headers=headers, timeout=timeout)

    # Helpful errors for common cases
    if r.status_code == 403:
        raise LeetCodeError(
            "LeetCode blocked the request (HTTP 403). "
            "This happens due to bot protection. Try again later or use VPN / different network."
        )
    if r.status_code == 429:
        raise LeetCodeError(
            "Rate limited by LeetCode (HTTP 429). Wait 1-2 minutes and retry."
        )
    if r.status_code != 200:
        raise LeetCodeError(f"LeetCode fetch failed: HTTP {r.status_code}.\nBody: {r.text[:300]}")

    data = r.json()

    if "errors" in data:
        raise LeetCodeError(f"LeetCode GraphQL error: {data['errors']}")

    q = (data.get("data") or {}).get("question")
    if not q:
        raise LeetCodeError("Problem not found. Check slug (example: add-two-numbers).")

    return q