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
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

CHECKS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CHECKS)

from g2 import subject_digest  # noqa: E402


def readable_copy(subject, suite):
    """The subject's tracked files and the suite, copied to a new directory that the check's user can
    read but not write: the code under test cannot change the checks or leave files for the upload."""
    work = tempfile.mkdtemp(prefix="afa-g3-")
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=subject, capture_output=True, check=True).stdout
    for rel in (p.decode() for p in tracked.split(b"\0") if p):
        os.makedirs(os.path.join(work, os.path.dirname(rel)), exist_ok=True)
        shutil.copyfile(os.path.join(subject, rel), os.path.join(work, rel))
    shutil.copytree(suite, os.path.join(work, "hidden-suite"), ignore=shutil.ignore_patterns(".git"))
    for root, dirs, files in os.walk(work):
        os.chmod(root, 0o755)
        for f in files:
            os.chmod(os.path.join(root, f), 0o644)
    return work


def self_test(prefix, work):
    """What the sandbox must allow for a check to mean anything, with no hidden content involved:
    start node, read the subject, and not write next to it. The output is kept (it holds no check)."""
    probes = {"node-runs": ["node", "-e", "0"],
              "subject-readable": ["node", "-e", "require('fs').readFileSync('web/api-client/invoices.ts')"],
              "no-write": ["node", "-e", "try{require('fs').writeFileSync('x','');process.exit(1)}catch{}"]}
    out = {}
    for name, argv in probes.items():
        p = subprocess.run(prefix + argv, cwd=work, capture_output=True, text=True, timeout=60)
        out[name] = p.returncode == 0
        if p.returncode:
            print(f"sandbox self-test {name} failed: {p.stderr.strip()[-500:]}", file=sys.stderr)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--subject", required=True)
    ap.add_argument("--suite", required=True)
    ap.add_argument("--intent", required=True)
    ap.add_argument("--revision", type=int, required=True)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--review", help="the reviewer's answer (checks/review.py); G3 passes only if it passes too")
    ap.add_argument("--no-sandbox", action="store_true", help="local tests only: run without nonet.sh")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    ids = sorted(f[: -len(".test.ts")] for f in os.listdir(args.suite) if f.endswith(".test.ts"))
    prefix = [] if args.no_sandbox else [os.path.join(CHECKS, "nonet.sh")]
    work = readable_copy(args.subject, args.suite)
    sandbox = self_test(prefix, work)
    results = {}
    for cid in ids:
        if not all(sandbox.values()):
            results[cid] = {"passed": False}
            continue
        p = subprocess.run(prefix + ["node", "--test", os.path.join(work, "hidden-suite", f"{cid}.test.ts")], cwd=work,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
        results[cid] = {"passed": p.returncode == 0}
    report = {"gate": "G3", "intentId": args.intent, "revision": args.revision,
              "subject": subject_digest(args.subject), "suite": subject_digest(args.suite),
              "commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=args.subject, capture_output=True,
                                       text=True, check=True).stdout.strip(),
              "reference": args.reference, "results": results, "sandbox": sandbox,
              "reviewer": "not run" if not args.review else json.load(open(args.review))}
    raw = json.dumps(report, indent=1, sort_keys=True).encode()
    with open(os.path.join(args.out, "report.json"), "wb") as f:
        f.write(raw)
    with open(os.path.join(CHECKS, "POLICY")) as f:
        policy = f.read().strip()
    evidence = {"gate": "G3", "intentId": args.intent, "revision": args.revision, "subject": report["subject"],
                "evaluator": "review-agent",
                "verdict": "pass" if ids and all(r["passed"] for r in results.values())
                and (not args.review or report["reviewer"].get("verdict") == "pass") else "fail",
                "reference": args.reference, "digest": "sha256:" + hashlib.sha256(raw).hexdigest(),
                "checks": ids, "suite": report["suite"], "policy": policy,
                "producedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with open(os.path.join(args.out, "evidence.json"), "w") as f:
        json.dump(evidence, f, indent=1)
    print(json.dumps({"verdict": evidence["verdict"], "results": {k: v["passed"] for k, v in results.items()}}))


if __name__ == "__main__":
    main()
