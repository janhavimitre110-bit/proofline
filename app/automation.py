"""Process one labeled checkout example. Preview unless explicitly publishing."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

from app.draft import ROOT, git, prepare
from app.reproduce import reproduce, _runner


def amount_for(title, labels):
    if "codex-fix" not in labels:
        return None
    match = re.fullmatch(r"Checkout crashes at 100% discount \[amount=([1-9][0-9]{0,5}|1000000)\]", title)
    return int(match[1]) if match else None


def gh(*args):
    return subprocess.check_output(["gh", *args], cwd=ROOT).decode().strip()


def process(number, publish=False):
    if number < 1:
        raise SystemExit("Expected a positive issue number")
    repo = json.loads(gh("repo", "view", "--json", "nameWithOwner"))["nameWithOwner"]
    issue = json.loads(gh("api", f"repos/{repo}/issues/{number}"))
    if "pull_request" in issue or issue["state"] != "open":
        return "Skipped closed issue or pull request"
    amount = amount_for(issue["title"], [label["name"] for label in issue["labels"]])
    if amount is None:
        return "Skipped unsupported issue or missing codex-fix label"
    branch = f"proofline/issue-{number}"
    if git(ROOT, "ls-remote", "origin", f"refs/heads/{branch}"):
        return f"Skipped existing branch {branch}"
    if _runner() != "docker" or git(ROOT, "branch", "--show-current") != "starter":
        raise SystemExit("Use Docker mode on starter")
    if git(ROOT, "status", "--porcelain"):
        raise SystemExit("Commit or set aside local changes first")
    result = reproduce(amount, 100, repair=True)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / "review"
        print(prepare(ROOT, folder, result))
        body = f"Related to #{number}\n\n" + result["draft"]["body"]
        print(body)
        if not publish:
            return "Preview only"
        if git(ROOT, "ls-remote", "origin", "refs/heads/starter").split()[:1] != [git(folder, "rev-parse", "HEAD")]:
            raise SystemExit("Starter changed. Sync and retry.")
        if git(ROOT, "remote", "get-url", "--push", "origin").removesuffix(".git") != f"https://github.com/{repo}":
            raise SystemExit("Expected matching HTTPS GitHub remote")
        title = f"Checkout demo for #{number} — guard free orders"
        git(folder, "commit", "-m", title)
        git(folder, "push", f"https://github.com/{repo}.git", f"HEAD:refs/heads/{branch}")
        return gh("pr", "create", "--repo", repo, "--head", branch, "--base", "starter",
                  "--draft", "--title", title, "--body", body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    print(process(args.number, args.publish))
