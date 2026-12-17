"""Preview a fresh Docker repair. Only --publish creates a remote branch."""
import argparse
from pathlib import Path
import subprocess
import tempfile
from uuid import uuid4

from app.reproduce import fixture, reproduce, _runner

ROOT = fixture.parents[1]
REPO = "janhavimitre110-bit/proofline"
REMOTE = f"https://github.com/{REPO}.git"


def git(folder, *args, patch=None):
    # Keep Git's LF blob format even when Windows translates text-mode stdin.
    data = patch.replace("\r\n", "\n").encode("utf-8") if patch is not None else None
    result = subprocess.run(["git", *args], cwd=folder, input=data,
                            stdout=subprocess.PIPE, check=True)
    return result.stdout.decode("utf-8").strip()


def prepare(root, folder, result):
    if not (result["runner"] == "docker" and result["verified"] and result["reproduced"]
            and result["review"]["approved"] and result["draft"] and result["patch"]):
        raise SystemExit("No approved Docker repair")
    git(root, "clone", "-c", "core.autocrlf=false", "--quiet", "--no-local", "--branch", "starter", str(root), str(folder))
    git(folder, "apply", "--index", "-", patch=result["patch"])
    name = "tests/test_free_order.py"
    with (folder / name).open("x", encoding="utf-8", newline="\n") as output:
        output.write(result["test"].replace("from checkout import", "from examples.checkout import"))
    git(folder, "add", name)
    if set(git(folder, "diff", "--cached", "--name-only").splitlines()) != {"examples/checkout.py", name}:
        raise SystemExit("Unexpected files in draft")
    return git(folder, "diff", "--cached")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ai", action="store_true", help="Request a new Gemini proposal")
    parser.add_argument("--publish", action="store_true", help="Push a demo branch and open a draft PR")
    args = parser.parse_args()
    if _runner() != "docker":
        raise SystemExit("Set PROOFLINE_RUNNER=docker first")
    if git(ROOT, "branch", "--show-current") != "starter" or git(ROOT, "status", "--porcelain"):
        raise SystemExit("Use a clean starter checkout")
    base = git(ROOT, "rev-parse", "HEAD")
    result = reproduce(500, 100, repair=True, ai=args.ai)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "review"
        print(prepare(ROOT, folder, result))
        draft = result["draft"]
        print(draft["body"])
        if not args.publish:
            return
        if (git(folder, "rev-parse", "HEAD") != base or
                git(ROOT, "ls-remote", REMOTE, "refs/heads/starter").split()[:1] != [base]):
            raise SystemExit("Starter changed. Sync and review again.")
        subprocess.run(["gh", "auth", "status", "--hostname", "github.com"], check=True)
        branch = "proofline/checkout-" + uuid4().hex[:10]
        git(folder, "commit", "-m", draft["title"])
        git(folder, "push", REMOTE, f"HEAD:refs/heads/{branch}")
        subprocess.run(["gh", "pr", "create", "--repo", REPO, "--base", "starter",
                        "--head", branch, "--draft", "--title", draft["title"],
                        "--body-file", "-"], input=draft["body"].encode("utf-8"), check=True)


if __name__ == "__main__":
    main()
