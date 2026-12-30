"""Recursive-descent parser for MiniLang (Task 2).

One method per nonterminal in grammar.ebnf. The left-recursive rules of the
grammar are written as loops (left-associative levels) or as right recursion
(right-associative '^'), since recursive descent cannot handle left recursion.

Precedence, lowest to highest:
    or | xor | and | not | comparison | + - | * / % | unary - | ^ | primary
"""
from . import variant as variant_mod
from .ast_nodes import (BinOp, Bool, Call, FunDef, If, Let, Max, Neg, Node,
                        Not, Num, Var)
from .errors import ParseError
from .lexer import Token, tokenize

ADD_OPS = ("+", "-")


class Parser:
    def __init__(self, tokens: list[Token], var):
        self.tokens = tokens
        self.count = len(tokens)
        self.pos = 0
        self.var = var
        # resolved once, so the grammar methods do not re-query the variant
        self.cmp_ops = {"<", "=="} | ({"<=", "!="} if var.has("cmp") else set())
        self.mul_ops = {"*", "/"} | ({"%"} if var.has("mod") else set())
        self.has_neg = var.has("neg")
        self.has_xor = var.has("xor")
        self.has_max = var.has("max")
        self.pow_right = var.pow_right

    # ---- helpers ----

    def peek(self, ahead: int = 0) -> Token:
        i = self.pos + ahead
        return self.tokens[i] if i < self.count else self.tokens[-1]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def check(self, kind: str, value: str | None = None) -> bool:
        tok = self.peek()
        return tok.kind == kind and (value is None or tok.value == value)

    def match(self, kind: str, value: str | None = None) -> bool:
        if self.check(kind, value):
            self.advance()
            return True
        return False

    def expect(self, kind: str, value: str | None = None,
               wanted: str | None = None) -> Token:
        if self.check(kind, value):
            return self.advance()
        tok = self.peek()
        if wanted is None:
            wanted = value if value is not None else kind.lower()
        raise ParseError(tok.line, tok.col, wanted)

    def at_op(self, options) -> bool:
        tok = self.peek()
        return tok.kind == "OP" and tok.value in options

    # ---- grammar ----

    def parse_program(self) -> Node:
        node = self.parse_expr()
        self.expect("EOF", wanted="end of input")
        return node

    def parse_expr(self) -> Node:
        # LetExpr, FunExpr and IfExpr are alternatives of Expr, not of Primary:
        # each ends in a trailing Expr, so allowing one as an operand would make
        # '1 - let x = 2 in x - 100' ambiguous. See the note in grammar.ebnf.
        tok = self.peek()
        if tok.kind == "KEYWORD":
            if tok.value == "let":
                return self.parse_let()
            if tok.value == "if":
                return self.parse_if()
        return self.parse_or()

    def parse_or(self) -> Node:
        node = self.parse_xor()
        while self.match("KEYWORD", "or"):
            node = BinOp("or", node, self.parse_xor())
        return node

    def parse_xor(self) -> Node:
        node = self.parse_and()
        if self.has_xor:
            while self.check("IDENT", "xor"):
                self.advance()
                node = BinOp("xor", node, self.parse_and())
        return node

    def parse_and(self) -> Node:
        node = self.parse_not()
        while self.match("KEYWORD", "and"):
            node = BinOp("and", node, self.parse_not())
        return node

    def parse_not(self) -> Node:
        if self.match("KEYWORD", "not"):
            return Not(self.parse_not())
        return self.parse_cmp()

    def parse_cmp(self) -> Node:
        node = self.parse_add()
        if self.at_op(self.cmp_ops):
            op = self.advance().value
            node = BinOp(op, node, self.parse_add())
            if self.at_op(self.cmp_ops):
                tok = self.peek()
                raise ParseError(tok.line, tok.col,
                                 "an operator other than a comparison "
                                 "(comparisons are non-associative)")
        return node

    def parse_add(self) -> Node:
        node = self.parse_mul()
        while self.at_op(ADD_OPS):
            op = self.advance().value
            node = BinOp(op, node, self.parse_mul())
        return node

    def parse_mul(self) -> Node:
        node = self.parse_neg()
        while self.at_op(self.mul_ops):
            op = self.advance().value
            node = BinOp(op, node, self.parse_neg())
        return node

    def parse_neg(self) -> Node:
        if self.has_neg and self.check("OP", "-"):
            self.advance()
            return Neg(self.parse_neg())
        return self.parse_pow()

    def parse_pow(self) -> Node:
        node = self.parse_primary()
        if self.pow_right:
            if self.check("OP", "^"):
                self.advance()
                return BinOp("^", node, self.parse_pow())
            return node
        while self.check("OP", "^"):
            self.advance()
            node = BinOp("^", node, self.parse_primary())
        return node

    def parse_primary(self) -> Node:
        tok = self.peek()
        # works whether the lexer reserves 'max' or returns it as an identifier
        if (self.has_max and tok.value == "max"
                and self.peek(1).kind == "OP" and self.peek(1).value == "("):
            return self.parse_max()
        if tok.kind == "INT":
            self.advance()
            return Num(int(tok.value))
        if tok.kind == "KEYWORD":
            if tok.value == "true":
                self.advance()
                return Bool(True)
            if tok.value == "false":
                self.advance()
                return Bool(False)
        if self.check("OP", "("):
            self.advance()
            node = self.parse_expr()
            self.expect("OP", ")")
            return node
        if tok.kind == "IDENT":
            self.advance()
            if self.match("OP", "("):
                arg = self.parse_expr()
                self.expect("OP", ")")
                return Call(tok.value, arg)
            return Var(tok.value)
        raise ParseError(tok.line, tok.col, "an expression")

    def parse_max(self) -> Node:
        self.advance()
        self.expect("OP", "(")
        left = self.parse_expr()
        self.expect("OP", ",")
        right = self.parse_expr()
        self.expect("OP", ")")
        return Max(left, right)

    def parse_let(self) -> Node:
        self.expect("KEYWORD", "let")
        if self.match("KEYWORD", "fun"):
            name = self.expect("IDENT", wanted="a function name").value
            self.expect("OP", "(")
            param = self.expect("IDENT", wanted="a parameter name").value
            self.expect("OP", ")")
            self.expect("OP", "=")
            body = self.parse_expr()
            self.expect("KEYWORD", "in")
            return FunDef(name, param, body, self.parse_expr())
        name = self.expect("IDENT", wanted="a variable name").value
        self.expect("OP", "=")
        value = self.parse_expr()
        self.expect("KEYWORD", "in")
        return Let(name, value, self.parse_expr())

    def parse_if(self) -> Node:
        self.expect("KEYWORD", "if")
        cond = self.parse_expr()
        self.expect("KEYWORD", "then")
        then_branch = self.parse_expr()
        self.expect("KEYWORD", "else")
        return If(cond, then_branch, self.parse_expr())


def parse(source: str, var=None) -> Node:
    return Parser(tokenize(source), var or variant_mod.current()).parse_program()
