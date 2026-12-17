import difflib

import pytest

from app.draft import git


@pytest.mark.parametrize("newline", ["\r\n", "\n"])
def test_apply_checkout_diff(tmp_path, newline):
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "config", "core.autocrlf", "false")
    name = "examples/checkout.py"
    source = tmp_path / name
    source.parent.mkdir()
    before = "def checkout():\n    share = first_item / total\n"
    after = before.replace("/ total", "/ total if total > 0 else 0.0")
    source.write_bytes(before.encode())
    git(tmp_path, "add", name)
    patch = "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                         "a/" + name, "b/" + name))
    git(tmp_path, "apply", "--index", "-", patch=patch.replace("\n", newline))
    assert source.read_bytes() == after.encode()
    assert git(tmp_path, "show", ":" + name) == after.strip()
