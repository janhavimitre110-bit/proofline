import ast

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict

from app.analysis import generate


class Proposal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expression: str


def validated_expression(text):
    if len(text) > 160 or not text.isascii() or not text.isprintable():
        raise ValueError
    tree = ast.parse(text.strip(), mode="eval")
    allowed = (ast.Expression, ast.IfExp, ast.Compare, ast.Eq, ast.NotEq,
               ast.Gt, ast.GtE, ast.Name, ast.Load, ast.Constant, ast.Div, ast.BinOp)
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise ValueError
        if isinstance(node, ast.Name) and node.id not in {"first_item", "total"}:
            raise ValueError
        if isinstance(node, ast.Constant) and (type(node.value) not in (float, int) or node.value != 0):
            raise ValueError
    if not isinstance(tree.body, ast.IfExp):
        raise ValueError
    return ast.unparse(tree)


def propose(source, failure):
    model, answer = generate(
        "Repair the checkout share calculation. Return only the right-hand side of "
        "the share assignment as a one-line Python conditional expression. Use only "
        "first_item, total, division, zero, and comparisons. A free order has share "
        "0.0. Preserve the existing calculation for positive totals. No markdown.",
        {"checkout": source, "failure": failure}, Proposal,
    )
    try:
        return model, validated_expression(answer.expression)
    except (SyntaxError, ValueError):
        raise HTTPException(502, "Rejected Gemini expression before execution.") from None
