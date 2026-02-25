from __future__ import annotations
import textwrap, tempfile, subprocess, sys, os
from dataclasses import dataclass

@dataclass
class SandboxResult:
    ok: bool
    output: str

def run_user_tests(solution_code: str, tests: str, timeout_sec: int = 3) -> SandboxResult:
    solution_code = (solution_code or "").strip()
    tests = (tests or "").strip()

    if not solution_code:
        return SandboxResult(False, "No solution code to run.")
    if not tests:
        return SandboxResult(False, "No tests provided.")

    program = textwrap.dedent(f"""
    # --- user solution ---
    {solution_code}

    # --- user tests ---
    def __run():
        {textwrap.indent(tests, "    ")}
    if __name__ == "__main__":
        __run()
    """).strip()

    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, "run.py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(program)

        try:
            proc = subprocess.run(
                [sys.executable, path],
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
            out = ""
            if proc.stdout:
                out += proc.stdout
            if proc.stderr:
                out += "\n[stderr]\n" + proc.stderr
            ok = proc.returncode == 0
            return SandboxResult(ok, out.strip() or "(no output)")
        except subprocess.TimeoutExpired:
            return SandboxResult(False, f"Timed out after {timeout_sec}s.")
