
"""MiniLang Task 3 - Static semantics and type checking."""

from minilang_kit.ast_nodes import (
    Node, Num, Bool, Var, BinOp, Not,
    Let, If, FunDef, Call, Max
)

from minilang_kit.errors import TypeCheckError


# MiniLang type representations
INT = "int"
BOOL = "bool"
FUNCTION = "int->int"


# Operator categories
ARITHMETIC_OPERATORS = {"+", "-", "*", "/", "^", "%"}
COMPARISON_OPERATORS = {"<", "=="}
BOOLEAN_OPERATORS = {"and", "or"}


def require_type(actual, expected, context):
    """Reject an expression if its type is incorrect."""

    if actual != expected:
        raise TypeCheckError(
            f"{context}: expected {expected}, got {actual}"
        )


def check(node: Node, env=None) -> str:
    """Return the static type of a MiniLang AST node.

    env is the inherited type environment.
    The returned value is the synthesized type.
    """

    if env is None:
        env = {}

    # Integer literal
    if isinstance(node, Num):
        return INT

    # Boolean literal
    if isinstance(node, Bool):
        return BOOL

    # Variable reference
    if isinstance(node, Var):

        if node.name not in env:
            raise TypeCheckError(
                f"undeclared variable '{node.name}'"
            )

        variable_type = env[node.name]

        if variable_type == FUNCTION:
            raise TypeCheckError(
                f"function '{node.name}' must be called"
            )

        return variable_type

    # Binary expressions
    if isinstance(node, BinOp):

        left_type = check(node.left, env)
        right_type = check(node.right, env)

        # Arithmetic including variant A: modulo
        if node.op in ARITHMETIC_OPERATORS:

            require_type(
                left_type, INT,
                f"left operand of '{node.op}'"
            )

            require_type(
                right_type, INT,
                f"right operand of '{node.op}'"
            )

            return INT

        # Comparison expressions
        if node.op in COMPARISON_OPERATORS:

            require_type(
                left_type, INT,
                f"left operand of '{node.op}'"
            )

            require_type(
                right_type, INT,
                f"right operand of '{node.op}'"
            )

            return BOOL

        # Boolean expressions
        if node.op in BOOLEAN_OPERATORS:

            require_type(
                left_type, BOOL,
                f"left operand of '{node.op}'"
            )

            require_type(
                right_type, BOOL,
                f"right operand of '{node.op}'"
            )

            return BOOL

        raise TypeCheckError(
            f"unsupported operator '{node.op}'"
        )

    # Boolean negation
    if isinstance(node, Not):

        operand_type = check(node.expr, env)

        require_type(
            operand_type, BOOL, "operand of 'not'"
        )

        return BOOL

    # Variable declaration
    if isinstance(node, Let):

        value_type = check(node.value, env)

        local_env = env.copy()
        local_env[node.name] = value_type

        return check(node.body, local_env)

    # Conditional expression
    if isinstance(node, If):

        condition_type = check(node.cond, env)

        require_type(
            condition_type, BOOL, "if condition"
        )

        then_type = check(node.then_branch, env)
        else_type = check(node.else_branch, env)

        if then_type != else_type:
            raise TypeCheckError(
                "if branches must have the same type: "
                f"got {then_type} and {else_type}"
            )

        return then_type

    # Non-recursive function definition
    if isinstance(node, FunDef):

        function_env = env.copy()
        function_env[node.param] = INT

        body_type = check(node.body, function_env)

        require_type(
            body_type, INT,
            f"return type of function '{node.name}'"
        )

        rest_env = env.copy()
        rest_env[node.name] = FUNCTION

        return check(node.rest, rest_env)

    # Function application
    if isinstance(node, Call):

        if node.name not in env:
            raise TypeCheckError(
                f"undeclared function '{node.name}'"
            )

        if env[node.name] != FUNCTION:
            raise TypeCheckError(
                f"'{node.name}' is not a function"
            )

        argument_type = check(node.arg, env)

        require_type(
            argument_type, INT,
            f"argument of function '{node.name}'"
        )

        return INT

    # Variant B: built-in maximum
    if isinstance(node, Max):

        left_type = check(node.left, env)
        right_type = check(node.right, env)

        require_type(
            left_type, INT,
            "first argument of max"
        )

        require_type(
            right_type, INT,
            "second argument of max"
        )

        return INT

    # Reject unsupported AST nodes
    raise TypeCheckError(
        f"unsupported expression: {type(node).__name__}"
    )
