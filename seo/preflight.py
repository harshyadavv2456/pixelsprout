#!/usr/bin/env python3
"""Gate for the one daily push (seo/PLAYBOOK.md). Exit 0 = safe to push, 1 = fix something, 3 = main already moved today.

  python3 seo/preflight.py --start   # at the beginning: what is waiting, has anything shipped today?
  python3 seo/preflight.py           # right before pushing
"""
import datetime
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECRET = re.compile(r"(AIza[0-9A-Za-z_-]{35}|sk-[A-Za-z0-9_-]{20,}|gsk_[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_\w{20,}|-----BEGIN [A-Z ]*PRIVATE KEY|eyJhbGciOi\S{40,})")


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def main():
    start = "--start" in sys.argv
    subprocess.run(["git", "fetch", "-q", "origin", "main", "+refs/heads/claude/seo-autopilot:refs/remotes/origin/claude/seo-autopilot"],
                   cwd=ROOT, capture_output=True)
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    midnight = datetime.datetime.now(ist).replace(hour=0, minute=0, second=0, microsecond=0)
    today = git("log", "origin/main", f"--since={midnight.isoformat()}", "--format=%h %cI %an: %s")
    waiting = git("log", "--oneline", "origin/main..origin/claude/seo-autopilot")
    print("Shipped today (IST):", today or "nothing")
    print("Waiting on claude/seo-autopilot:", waiting or "nothing")
    if start:
        return 3 if today else 0

    problems = []
    if git("rev-list", "--count", "HEAD..origin/main") not in ("0", ""):
        problems.append("main has commits you do not have: git pull --rebase origin main")
    for f in ("vercel.json", "games-index.json", "guides-index.json"):
        try:
            json.load(open(os.path.join(ROOT, f), encoding="utf-8"))
        except ValueError as e:
            problems.append(f"{f} is not valid JSON: {e}")
    enabled = json.load(open(os.path.join(ROOT, "vercel.json"), encoding="utf-8")).get("git", {}).get("deploymentEnabled")
    if not isinstance(enabled, dict) or enabled.get("*") is not False or not enabled.get("main"):
        problems.append("vercel.json no longer limits deploys to main")
    diff = git("diff", "origin/main", "--unified=0", "--", ".", ":!.claude")
    if any(SECRET.search(line) for line in diff.splitlines() if line.startswith("+")):
        problems.append("something that looks like a key or token is in the changes")
    deleted = [f for f in git("diff", "--name-only", "--diff-filter=D", "origin/main").splitlines() if f.endswith(".html")]
    if len(deleted) > 10:
        problems.append(f"{len(deleted)} pages deleted: needs the owner's yes")
    newly = 0
    for f in git("diff", "--name-only", "--diff-filter=M", "origin/main", "-G", "noindex", "--", "*.html").splitlines():
        old, new = git("show", f"origin/main:{f}"), open(os.path.join(ROOT, f), encoding="utf-8").read()
        newly += 'content="noindex' in new and 'content="noindex' not in old
    if newly > 10 and "--owner-approved-noindex" not in sys.argv:
        problems.append(f"{newly} pages newly noindexed: needs the owner's yes")
    health = subprocess.run([sys.executable, os.path.join(ROOT, "check-seo-health.py")], cwd=ROOT, capture_output=True, text=True)
    print(health.stdout.strip())
    if health.returncode:
        problems.append("health check has CRITICAL issues")
    for p in problems:
        print("FIX:", p)
    if problems:
        return 1
    if today:
        print("STOP: main already moved today. One push a day; keep the work for tomorrow.")
        return 3
    print("OK to push once.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
