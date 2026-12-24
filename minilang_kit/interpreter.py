"""Interpreter for MiniLang (Task 4).

Big-step operational semantics (Appendix B of the report). `scope` is
'static' or 'dynamic' and only changes the environment used for the body of a
function at a call:

    static   env of the function definition (stored in the closure)
    dynamic  env at the call site
"""
from dataclasses import dataclass

from .ast_nodes import (BinOp, Bool, Call, FunDef, If, Let, Max, Neg, Node,
                        Not, Num, Var)
from .errors import RuntimeErrorML


@dataclass
class Closure:
    """A function value. `env` is the defining environment under static
    scoping and None under dynamic scoping."""
    param: str
    body: Node
    env: dict | None


def _idiv(a: int, b: int) -> int:
    """Integer division rounding toward zero (Python's // rounds down)."""
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def _binop(node: BinOp, env: dict, scope: str):
    if node.op == "and":
        return bool(evaluate(node.left, env, scope)
                    and evaluate(node.right, env, scope))
    if node.op == "or":
        return bool(evaluate(node.left, env, scope)
                    or evaluate(node.right, env, scope))

    a = evaluate(node.left, env, scope)
    b = evaluate(node.right, env, scope)
    match node.op:
        case "+":
            return a + b
        case "-":
            return a - b
        case "*":
            return a * b
        case "/":
            if b == 0:
                raise RuntimeErrorML("division by zero")
            return _idiv(a, b)
        case "%":
            if b == 0:
                raise RuntimeErrorML("modulo by zero")
            return a - b * _idiv(a, b)
        case "^":
            if b < 0:
                raise RuntimeErrorML("negative exponent")
            return a ** b
        case "<":
            return a < b
        case "<=":
            return a <= b
        case "==":
            return a == b
        case "!=":
            return a != b
        case "xor":
            return a != b
    raise RuntimeErrorML(f"unknown operator '{node.op}'")


def evaluate(node: Node, env: dict, scope: str = "static"):
    if isinstance(node, Num):
        return node.value

    if isinstance(node, Bool):
        return node.value

    if isinstance(node, Var):
        if node.name not in env:
            raise RuntimeErrorML(f"undefined variable '{node.name}'")
        return env[node.name]

    if isinstance(node, Not):
        return not evaluate(node.expr, env, scope)

    if isinstance(node, Neg):
        return -evaluate(node.expr, env, scope)

    if isinstance(node, Max):
        return max(evaluate(node.left, env, scope),
                   evaluate(node.right, env, scope))

    if isinstance(node, BinOp):
        return _binop(node, env, scope)

    if isinstance(node, If):
        branch = node.then_branch if evaluate(node.cond, env, scope) else node.else_branch
        return evaluate(branch, env, scope)

    if isinstance(node, Let):
        value = evaluate(node.value, env, scope)
        return evaluate(node.body, {**env, node.name: value}, scope)

    if isinstance(node, FunDef):
        closure = Closure(node.param, node.body,
                          dict(env) if scope == "static" else None)
        return evaluate(node.rest, {**env, node.name: closure}, scope)

    if isinstance(node, Call):
        fn = env.get(node.name)
        if not isinstance(fn, Closure):
            raise RuntimeErrorML(f"'{node.name}' is not a function")
        arg = evaluate(node.arg, env, scope)
        outer = fn.env if scope == "static" else env
        return evaluate(fn.body, {**outer, fn.param: arg}, scope)

    raise RuntimeErrorML(f"cannot evaluate {type(node).__name__}")


def format_value(value) -> str:
    """Print values as required: 7, true or false."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
