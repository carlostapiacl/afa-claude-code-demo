"""G3 of the toy intent: the hidden checks on the frozen subject, and the evidence item they give.

    python3 checks/g3.py OUT_DIR --subject DIR --suite DIR --intent INT-214 --revision 2 --reference URL

Run by the G3 workflow, which is always the default branch's (workflow_run), never the subject's. The
suite is checked out inside the subject (DIR/hidden-suite), untracked, so it is not part of the
subject's digest. Each hidden check is a file <id>.test.ts run with `node --test` through
checks/nonet.sh (no network) with all its output discarded: the public log and the report carry the
check ids and pass or fail, never the checks' content or messages.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

CHECKS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CHECKS)

from g2 import subject_digest  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--subject", required=True)
    ap.add_argument("--suite", required=True)
    ap.add_argument("--intent", required=True)
    ap.add_argument("--revision", type=int, required=True)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--no-sandbox", action="store_true", help="local tests only: run without nonet.sh")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    ids = sorted(f[: -len(".test.ts")] for f in os.listdir(args.suite) if f.endswith(".test.ts"))
    prefix = [] if args.no_sandbox else [os.path.join(CHECKS, "nonet.sh")]
    results = {}
    for cid in ids:
        p = subprocess.run(prefix + ["node", "--test", os.path.join(args.suite, f"{cid}.test.ts")], cwd=args.subject,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
        results[cid] = {"passed": p.returncode == 0}
    report = {"gate": "G3", "intentId": args.intent, "revision": args.revision,
              "subject": subject_digest(args.subject), "suite": subject_digest(args.suite),
              "commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=args.subject, capture_output=True,
                                       text=True, check=True).stdout.strip(),
              "reference": args.reference, "results": results,
              "reviewer": "not run: the reviewer's token is not set yet (VERIFY.md)"}
    raw = json.dumps(report, indent=1, sort_keys=True).encode()
    with open(os.path.join(args.out, "report.json"), "wb") as f:
        f.write(raw)
    with open(os.path.join(CHECKS, "POLICY")) as f:
        policy = f.read().strip()
    evidence = {"gate": "G3", "intentId": args.intent, "revision": args.revision, "subject": report["subject"],
                "evaluator": "review-agent",
                "verdict": "pass" if ids and all(r["passed"] for r in results.values()) else "fail",
                "reference": args.reference, "digest": "sha256:" + hashlib.sha256(raw).hexdigest(),
                "checks": ids, "suite": report["suite"], "policy": policy,
                "producedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with open(os.path.join(args.out, "evidence.json"), "w") as f:
        json.dump(evidence, f, indent=1)
    print(json.dumps({"verdict": evidence["verdict"], "results": {k: v["passed"] for k, v in results.items()}}))


if __name__ == "__main__":
    main()
