from __future__ import annotations
import os
import re

from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from .db import init_db, get_db
from .models import Attempt
from .services import solve_problem

load_dotenv()

app = FastAPI(title="LeetCode GPT Solver (Practice Assistant)")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


@app.on_event("startup")
def _startup():
    init_db()


def default_model() -> str:
    return os.getenv("OPENAI_MODEL", "gpt-4o-mini")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "default_model": default_model()}
    )


@app.post("/solve", response_class=HTMLResponse)
def solve(
    request: Request,
    slug: str = Form(...),
    model: str = Form(None),
    user_tests: str = Form(""),
    db: Session = Depends(get_db),
):
    model = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")
    language = "python"

    # ✅ --- NEW: Allow full URL or slug ---
    slug = slug.strip()

    # If full URL pasted, extract slug
    m = re.search(r"leetcode\.com/problems/([^/]+)/?", slug)
    if m:
        slug = m.group(1)
    # ---------------------------------------

    attempt = Attempt(
        created_at="",
        slug=slug,
        title=None,
        difficulty=None,
        language=language,
        model=model,
        status="running",
        error=None,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    try:
        r = solve_problem(
            slug=slug,
            language=language,
            model=model,
            user_tests=user_tests,
        )

        attempt.created_at = r["created_at"]
        attempt.title = r["title"]
        attempt.difficulty = r["difficulty"]
        attempt.solution_code = r["code"]
        attempt.explanation_md = r["explanation_md"]
        attempt.tests = user_tests
        attempt.test_output = r["test_output"]
        attempt.status = "ok"
        attempt.error = None
        attempt.prompt_tokens = r["usage"].prompt_tokens
        attempt.completion_tokens = r["usage"].completion_tokens
        attempt.total_tokens = r["usage"].total_tokens

        db.commit()

        return templates.TemplateResponse(
            "result.html",
            {"request": request, "r": r}
        )

    except Exception as e:
        attempt.status = "error"
        attempt.error = str(e)
        db.commit()

        r = {
            "slug": slug,
            "title": slug,
            "difficulty": "Unknown",
            "content_html": "",
            "examples": "",
            "raw_text": "",
            "code": "",
            "explanation_md": "",
            "explanation_html": "",
            "safety_issues": [],
            "test_ok": None,
            "test_output": None,
            "model": model,
            "usage": type("U", (), {
                "prompt_tokens": None,
                "completion_tokens": None,
                "total_tokens": None
            })(),
            "created_at": "",
            "error": str(e),
        }

        return templates.TemplateResponse(
            "result.html",
            {"request": request, "r": r}
        )


@app.get("/history", response_class=HTMLResponse)
def history(request: Request, db: Session = Depends(get_db)):
    rows = db.query(Attempt).order_by(Attempt.id.desc()).limit(50).all()
    return templates.TemplateResponse(
        "history.html",
        {"request": request, "rows": rows}
    )


@app.get("/analytics", response_class=HTMLResponse)
def analytics(request: Request, db: Session = Depends(get_db)):
    rows = db.query(Attempt).all()

    total = len(rows)
    ok = sum(1 for r in rows if r.status == "ok")
    err = total - ok

    by_diff = {}
    by_slug = {}
    tokens = 0

    for r in rows:
        d = r.difficulty or "Unknown"
        by_diff[d] = by_diff.get(d, 0) + 1
        by_slug[r.slug] = by_slug.get(r.slug, 0) + 1
        if r.total_tokens:
            tokens += r.total_tokens

    top_slugs = sorted(by_slug.items(), key=lambda x: x[1], reverse=True)[:8]

    return templates.TemplateResponse(
        "analytics.html",
        {
            "request": request,
            "total": total,
            "ok": ok,
            "err": err,
            "tokens": tokens,
            "by_diff": by_diff,
            "top_slugs": top_slugs,
        }
    )