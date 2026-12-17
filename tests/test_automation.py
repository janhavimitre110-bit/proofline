import pytest


def test_label():
    from app.automation import amount_for
    assert amount_for("Checkout crashes at 100% discount [amount=500]", ["codex-fix"]) == 500


@pytest.mark.parametrize("title,labels", [
    ("Checkout crashes at 100% discount [amount=500]", []),
    ("Checkout crashes at 100% discount [amount=0]", ["codex-fix"]),
    ("Checkout crashes at 100% discount [amount=5] extra", ["codex-fix"]),
    ("Unrelated error", ["codex-fix"]),
])
def test_skip(title, labels):
    from app.automation import amount_for
    assert amount_for(title, labels) is None


def test_existing_branch_skips(monkeypatch):
    import json
    from app import automation
    replies = iter([{"nameWithOwner": "owner/repo"},
                    {"title": "Checkout crashes at 100% discount [amount=500]",
                     "state": "open", "labels": [{"name": "codex-fix"}]}])
    monkeypatch.setattr(automation, "gh", lambda *args: json.dumps(next(replies)))
    monkeypatch.setattr(automation, "git", lambda *args: "existing")
    assert "Skipped existing" in automation.process(2, True)
