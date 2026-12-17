"""Infer a single comparison change without executing submitted Python."""
import difflib
import keyword
import operator
import re

OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt,
       ">=": operator.ge, "==": operator.eq, "!=": operator.ne}
FUNCTION = re.compile(
    r"def ([a-zA-Z_]\w*)\(([a-zA-Z_]\w*)\):\n"
    r" +return +\2 *(<=|>=|==|!=|<|>) *(-?(?:0|[1-9][0-9]{0,9})) *\n?", re.ASCII
)


def infer(source, checks):
    source = source.replace("\r\n", "\n")
    match = FUNCTION.fullmatch(source)
    if not match or any(keyword.iskeyword(s) or s == "__debug__" for s in match.groups()[:2]):
        raise ValueError("Use a two-line function with one argument compared to an integer.")
    name, _, current, limit = match.groups()
    limit = int(limit)
    expected = dict(checks)
    if len(expected) != len(checks):
        raise ValueError("Give each input just one expected result.")

    def outcomes(op):
        return [OPS[op](x, limit) for x in expected]

    before = outcomes(current)
    candidates = [op for op in OPS if outcomes(op) == list(expected.values())]
    failed = current not in candidates
    result = dict(before=before, checks=checks, reproduced=failed, verified=False,
                  candidates=candidates, patch="", test="", after=None)
    if not failed:
        return result
    if len(candidates) != 1:
        # At a fixed threshold the integer domain has exactly three regions.
        result["probe"] = next((x for x in (limit, limit-1, limit+1)
                                if len({OPS[op](x, limit) for op in candidates}) > 1), None)
        return result
    op = candidates[0]
    fixed = source[:match.start(3)] + op + source[match.end(3):]
    patch = difflib.unified_diff(source.splitlines(), fixed.splitlines(),
                                 "a/rule.py", "b/rule.py", lineterm="")
    test = f"from rule import {name} as predicate\n\ndef test_boundary():\n"
    test += "".join(f"    assert predicate({x}) is {v}\n" for x, v in checks)
    return dict(result, after=outcomes(op), verified=True, fixed=fixed,
                patch="\n".join(patch)+"\n", test=test)
