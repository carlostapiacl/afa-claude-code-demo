"""G0, G1 and G4: a person's approval, recorded by GitHub, as an evidence item.

    python3 checks/people.py GATE OUT_DIR --reference URL --run-id ID --repo OWNER/NAME

Run by the people workflow after GitHub's Environment `afa-<GATE>` was approved by its required reviewer.
The job only starts once a person approved it; this script reads who did from GitHub's API (the run's
approvals) and writes OUT_DIR/report.json and OUT_DIR/evidence.json. The subject is computed here from
afa/bundle.json with the reference checker's digests (checks/afa_validate.py, a copy of
reference/validate.py): G0 judges the intent, G1 the plan, G4 the accepted subject it releases. The
workflow attests report.json, as G2 and G3 do.
"""

import argparse
import hashlib
import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone

CHECKS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CHECKS)

import sys  # noqa: E402
sys.path.insert(0, CHECKS)
import afa_validate  # noqa: E402


def approvals(repo, run_id, token):
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/runs/{run_id}/approvals",
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gate", choices=["G0", "G1", "G4"])
    ap.add_argument("out")
    ap.add_argument("--reference", required=True)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--repo", required=True)
    args = ap.parse_args()
    with open(os.path.join(ROOT, "afa", "bundle.json")) as f:
        bundle = json.load(f)
    subject = {"G0": afa_validate.intent_digest, "G1": afa_validate.plan_digest,
               "G4": lambda b: b["subject"]}[args.gate](bundle)
    env = f"afa-{args.gate}"
    found = [a for a in approvals(args.repo, args.run_id, os.environ["GITHUB_TOKEN"])
             if a.get("state") == "approved" and any(e.get("name") == env for e in a.get("environments", []))]
    if not found:
        raise SystemExit(f"no approval of {env} in this run")
    login = found[-1]["user"]["login"]
    with open(os.path.join(CHECKS, "people.json")) as f:
        principal = json.load(f)[args.gate].get(login)
    if principal is None:
        raise SystemExit(f"{login} is not a person of the bundle for {args.gate}")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    intent = bundle["intent"]
    report = {"gate": args.gate, "intentId": intent["id"], "revision": intent["revision"], "subject": subject,
              "commit": commit, "reference": args.reference, "environment": env,
              "approver": {"login": login, "principal": principal, "comment": found[-1].get("comment") or ""}}
    raw = json.dumps(report, indent=1, sort_keys=True).encode()
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "report.json"), "wb") as f:
        f.write(raw)
    with open(os.path.join(CHECKS, "POLICY")) as f:
        policy = f.read().strip()
    evidence = {"gate": args.gate, "intentId": intent["id"], "revision": intent["revision"], "subject": subject,
                "evaluator": principal, "verdict": "pass", "reference": args.reference,
                "digest": "sha256:" + hashlib.sha256(raw).hexdigest(), "checks": [], "suite": None, "policy": policy,
                "producedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    with open(os.path.join(args.out, "evidence.json"), "w") as f:
        json.dump(evidence, f, indent=1)
    print(json.dumps({"gate": args.gate, "subject": subject, "approver": principal}))


if __name__ == "__main__":
    main()
