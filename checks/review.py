"""G3's reviewer: a separate Claude Code run with read-only tools on the subject, and no producer transcript.

    python3 checks/review.py SUBJECT_COPY OUT.json

Run by the G3 workflow before the hidden suite is checked out, on a copy of the subject made with
`git archive` (no .git), so the reviewer cannot read the hidden checks or run anything. Its answer is a
verdict and short findings, about the visible contract only; it never sees the hidden suite, so nothing
of it can reach the public log through the reviewer.
"""

import json
import os
import re
import subprocess
import sys

PROMPT = """You are the independent reviewer (gate G3) of a change made by another agent, in the repository in
the current folder. You did not write it and have no record of how it was written. The intent, INT-214:
the invoices page lets a user filter invoices by status (all, open, paid) and by an issue date range
[from, to], both bounds inclusive when given. The change is web/api-client/filters.ts (filterInvoices),
web/components/Filters.tsx and web/pages/invoices.tsx. Read them and the type in web/api-client/invoices.ts.
Judge only whether the change does what the intent says, correctly, including edge cases of the bounds.
Answer with one JSON object and nothing else: {"verdict": "pass" or "fail", "findings": ["...", ...]},
at most five findings of one sentence each."""


def main():
    subject, out = sys.argv[1], sys.argv[2]
    p = subprocess.run(["claude", "-p", PROMPT, "--output-format", "json", "--max-turns", "10",
                        "--max-budget-usd", "0.50", "--tools", "Read,Glob,Grep", "--setting-sources", "user",
                        "--strict-mcp-config", "--permission-mode", "default"],
                       cwd=subject, capture_output=True, text=True, timeout=600)
    review = {"verdict": "fail", "findings": [], "error": None}
    try:
        result = json.loads(p.stdout.strip().splitlines()[-1])
        text = result.get("result") or ""
        m = re.search(r"\{.*\}", text, re.S)
        answer = json.loads(m.group(0)) if m else {}
        if answer.get("verdict") in ("pass", "fail"):
            review["verdict"] = answer["verdict"]
            review["findings"] = [str(f)[:300] for f in answer.get("findings", [])][:5]
        else:
            review["error"] = "no verdict in the reviewer's answer"
        review["costUsdEstimate"] = result.get("total_cost_usd")
        review["turns"] = result.get("num_turns")
    except (ValueError, IndexError) as e:
        review["error"] = f"unreadable reviewer output ({type(e).__name__}); exit {p.returncode}"
    review["claude"] = subprocess.run(["claude", "--version"], capture_output=True, text=True).stdout.strip()
    with open(out, "w") as f:
        json.dump(review, f, indent=1)
    print(json.dumps({"verdict": review["verdict"], "error": review["error"]}))


if __name__ == "__main__":
    main()
