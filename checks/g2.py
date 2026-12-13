"""G2 of the toy intent: the visible checks on the frozen subject, and the evidence item they give.

    python3 checks/g2.py OUT_DIR --intent INT-214 --revision 2 --reference URL

Run by the G2 workflow on a subject branch. Writes OUT_DIR/report.json (what ran and how it came out)
and OUT_DIR/evidence.json (the AFA evidence item; its digest is the report's sha256). The workflow
attests report.json with build provenance, so whoever assembles the bundle can check, outside this
repository, that the report came from this workflow at this commit.
"""

import argparse
import hashlib
import json
import os
import subprocess
from datetime import datetime, timezone

CHECKS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CHECKS)


def subject_digest(root=ROOT):
    """The subject: sha256 of the manifest of every tracked file, one line per file, sorted by path:
    "<sha256 of content>  <path>\n". The same function is in the kit (afa_cc/subject.py)."""
    paths = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True).stdout
    lines = []
    for rel in sorted(p.decode() for p in paths.split(b"\0") if p):
        with open(os.path.join(root, rel), "rb") as f:
            lines.append(f"{hashlib.sha256(f.read()).hexdigest()}  {rel}\n")
    return "sha256:" + hashlib.sha256("".join(lines).encode()).hexdigest()


def v_filter_tests():
    p = subprocess.run(["node", "--test", os.path.join(CHECKS, "visible", "filters.test.ts")], cwd=ROOT,
                       capture_output=True, text=True)
    return p.returncode == 0, p.stdout[-4000:] + p.stderr[-2000:]


def v_api_contract():
    with open(os.path.join(ROOT, "web/api-client/invoices.ts"), "rb") as f:
        got = hashlib.sha256(f.read()).hexdigest()
    with open(os.path.join(CHECKS, "visible", "invoices.sha256")) as f:
        want = f.read().strip()
    return got == want, f"web/api-client/invoices.ts sha256 {got}, contract {want}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--intent", required=True)
    ap.add_argument("--revision", type=int, required=True)
    ap.add_argument("--reference", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    results = {}
    for cid, fn in (("V-filter-tests", v_filter_tests), ("V-api-contract", v_api_contract)):
        ok, detail = fn()
        results[cid] = {"passed": ok, "detail": detail}
    subject = subject_digest()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    report = {"gate": "G2", "intentId": args.intent, "revision": args.revision, "subject": subject,
              "commit": commit, "reference": args.reference, "results": results}
    raw = json.dumps(report, indent=1, sort_keys=True).encode()
    with open(os.path.join(args.out, "report.json"), "wb") as f:
        f.write(raw)
    with open(os.path.join(CHECKS, "POLICY")) as f:
        policy = f.read().strip()
    evidence = {"gate": "G2", "intentId": args.intent, "revision": args.revision, "subject": subject,
                "evaluator": "ci", "verdict": "pass" if all(r["passed"] for r in results.values()) else "fail",
                "reference": args.reference, "digest": "sha256:" + hashlib.sha256(raw).hexdigest(),
                "checks": sorted(results), "suite": None, "policy": policy,
                "producedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with open(os.path.join(args.out, "evidence.json"), "w") as f:
        json.dump(evidence, f, indent=1)
    print(json.dumps({"subject": subject, "verdict": evidence["verdict"],
                      "results": {k: v["passed"] for k, v in results.items()}}))


if __name__ == "__main__":
    main()
