"""Deterministic review of the checkout demo's single assignment."""
from app.proposal import validated_expression


def audit(before, after, passed):
    old, new = before.splitlines(), after.splitlines()
    changes = [(a, b) for a, b in zip(old, new) if a != b]
    minimal = len(old) == len(new) and len(changes) == 1
    safe = False
    if minimal:
        removed, added = changes[0]
        prefix = "    share = "
        if removed == prefix + "first_item / total" and added.startswith(prefix):
            try:
                safe = prefix + validated_expression(added[len(prefix):]) == added
            except (ValueError, SyntaxError):
                pass
    checks = {"single_line": minimal, "restricted_expression": safe, "tests_passed": passed}
    return {"approved": all(checks.values()), "checks": checks}


def preview(result):
    if not (result["reproduced"] and result["verified"] and result["review"]["approved"]):
        return None
    body = f"""## Checkout demo
A full discount leaves a zero denominator in the first item allocation.
The guard assigns zero share to a free order.

Runner — {result['runner']} · Proposal — {result['model'] or 'local rule'}

## Regression
```python
{result['test']}```

## Baseline, reproduction and verification
```text
{result['baseline']}{result['log']}{result['after']}```

Review only. Close without merging to preserve the intentionally failing demo.
"""
    return {"title": "Guard checkout allocation on fully discounted orders", "body": body}
