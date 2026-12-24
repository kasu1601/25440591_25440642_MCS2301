"""Lexer for MiniLang.

Turns source text into a list of Token objects, each with a 1-based line and
column so the parser can report errors as
    PARSE ERROR at <line>:<col>: expected <token>

Comments start with '#' and run to the end of the line (use them for the
expected output in your test programs).

The lexer recognises the tokens of every variant (% <= != , and the minus
sign). Words such as 'xor' and 'max' are returned as IDENT tokens; if your
variant needs one of them as a keyword, add it to VARIANT_KEYWORDS.
"""
import string
from dataclasses import dataclass

from .errors import ParseError

KEYWORDS = {"let", "in", "fun", "if", "then", "else", "true", "false",
            "and", "or", "not"}

# 'max' is construct B of our variant (d2 = 2), so it is reserved.
VARIANT_KEYWORDS: set[str] = {"max"}

# Longest operators first, so '<=' is not read as '<' followed by '='.
# Identifiers and numbers use ASCII only, the same as the Java kit.
DIGITS = set(string.digits)
LETTERS = set(string.ascii_letters)

OPERATORS = ["<=", "==", "!=", "+", "-", "*", "/", "^", "%", "<", "=",
             "(", ")", ","]

# Derived once, so a token costs a set lookup instead of a scan of OPERATORS.
ALL_KEYWORDS = KEYWORDS | VARIANT_KEYWORDS
OPERATORS_2 = {op for op in OPERATORS if len(op) == 2}
OPERATORS_1 = {op for op in OPERATORS if len(op) == 1}


@dataclass
class Token:
    kind: str   # 'INT', 'IDENT', 'KEYWORD', 'OP' or 'EOF'
    value: str  # the text of the token ('' for EOF)
    line: int
    col: int

    def __repr__(self) -> str:
        return f"Token({self.kind}, {self.value!r}, {self.line}:{self.col})"


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    i, line, col = 0, 1, 1
    n = len(source)
    while i < n:
        ch = source[i]
        if ch == "\n":
            i, line, col = i + 1, line + 1, 1
            continue
        if ch in " \t\r":
            i, col = i + 1, col + 1
            continue
        if ch == "#":                      # comment to end of line
            while i < n and source[i] != "\n":
                i += 1
            continue
        start_col = col
        if ch in DIGITS:
            j = i
            while j < n and source[j] in DIGITS:
                j += 1
            tokens.append(Token("INT", source[i:j], line, start_col))
            col += j - i
            i = j
            continue
        if ch in LETTERS:
            j = i
            while j < n and (source[j] in LETTERS or source[j] in DIGITS
                             or source[j] == "_"):
                j += 1
            word = source[i:j]
            kind = "KEYWORD" if word in ALL_KEYWORDS else "IDENT"
            tokens.append(Token(kind, word, line, start_col))
            col += j - i
            i = j
            continue
        two = source[i:i + 2]          # two-character operators first
        if two in OPERATORS_2:
            tokens.append(Token("OP", two, line, start_col))
            i, col = i + 2, col + 2
            continue
        if ch in OPERATORS_1:
            tokens.append(Token("OP", ch, line, start_col))
            i, col = i + 1, col + 1
            continue
        raise ParseError(line, col, f"a valid token, found '{ch}'")
    tokens.append(Token("EOF", "", line, col))
    return tokens
