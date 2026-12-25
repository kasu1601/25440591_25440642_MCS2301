# Report working notes

Facts, figures and the argument each section has to make — **in note form, for you
to write up in your own words.** The brief requires that every sentence of the
report is your group's own, and the individual viva asks you to explain the
grammar, parser, type checker and interpreter including your partner's parts.

Limit: 6 pages, excluding the title page, Section 7 and the appendices.
Every section from 2 to 6 needs a *Contributors:* line naming who did that part.

---

## Title page

Full name, index number and email of both members; d1 and d2 and the two extra
constructs; Git repository URL and the commit hash of the `final` tag; the
unlisted YouTube URL. The same two links also go in `links.txt` in the LMS ZIP.

Still missing — these are ours to supply, so fill them in last:

| Item | Where it also has to go | Status |
|---|---|---|
| Unlisted YouTube URL | title page, `README.md` line 13, `links.txt` | **TODO** |
| Commit hash of the `final` tag | title page | **TODO** — tag the final commit first, then `git rev-parse final` |
| Git repository URL | title page, `links.txt` | **TODO** |

---

## Section 1 — Variant

| | |
|---|---|
| Index numbers | 25440591 (smaller → d1), 25440642 (larger → d2) |
| d1, d2 | 1, 2 |
| Rule 1 | d1 is **odd** → `^` is **left**-associative → `2 ^ 3 ^ 2` = 64 |
| Construct A (d1 = 1) | modulo `e1 % e2`, same level and associativity as `* /`, int × int → int |
| Construct B (d2 = 2) | built-in `max(e1, e2)`, call syntax, int × int → int |

Rows 1 and 2 of the digit table are different, so no wrap-around was needed.

Three test sentences: `2 ^ 3 ^ 2 - 4 - 1 * 1`, `7 % 3 * 2 + 1`, `max(1 + 2, 3) * 2`.

---

## Section 2 — Syntax (Task 1)

Grammar: `grammar.ebnf`. If it doesn't fit, key rules here and the full grammar
in Appendix D.

**Why it is unambiguous.** Make these points:

- One nonterminal per precedence level, each defined *only* in terms of the next
  tighter level: `or → and → not → cmp → add → mul → pow → primary`. An operator
  can therefore only be attached at its own level, so the level at which any
  operator attaches is forced.
- `{ }` repetition at a level, implemented as a loop that folds each new operand
  into the accumulated **left** subtree, is what makes `+ - * / %` left-associative,
  and it admits only one grouping.
- `pow_expr = primary , { "^" , primary }` — the right operand is `primary`, not
  `pow_expr`. A second `^` therefore cannot be absorbed on the right, so
  `2 ^ 3 ^ 2` has the single derivation `(2 ^ 3) ^ 2`. Contrast with the
  right-associative form `primary , [ "^" , pow_expr ]` that a d1-even group writes.
- `cmp_expr = add_expr , [ cmp_op , add_expr ]` — an *optional single* occurrence,
  so comparisons are non-associative. Note the stronger point: `a < b < c` is not
  ambiguous, it has **no** derivation at all, and the parser rejects it.
- `not_expr = "not" , not_expr | cmp_expr` is right-recursive and the two
  alternatives are told apart by the leading token.
- Every alternative of `primary` starts with a distinct token (integer, `true`,
  `false`, `let`, `if`, `max`, identifier, `(`). The only overlap is
  `identifier` against `identifier "(" expr ")"`, settled with one token of
  lookahead.
- No rule is left-recursive, so no derivation can loop.

Parse trees for the three sentences: `parse_tree.txt`. **Note the brief is
inconsistent** — page 4 asks for them in Section 2, pages 5–7 say Appendix D.
Safest is Appendix D with a pointer from Section 2.

---

## Section 3 — Parser (Task 2)

**Left-recursive rules rewritten.** Say which and how. All four binary levels had
the shape `A = A op B | B`, which recursive descent cannot handle (infinite
recursion on the first alternative). Each became EBNF repetition and then a loop:

| Rewritten | From | To |
|---|---|---|
| `or_expr` | `or_expr "or" and_expr \| and_expr` | `and_expr , { "or" , and_expr }` |
| `and_expr` | `and_expr "and" not_expr \| not_expr` | `not_expr , { "and" , not_expr }` |
| `add_expr` | `add_expr ("+"\|"-") mul_expr \| mul_expr` | `mul_expr , { ( "+" \| "-" ) , mul_expr }` |
| `mul_expr` | `mul_expr mul_op pow_expr \| pow_expr` | `pow_expr , { mul_op , pow_expr }` |
| `pow_expr` | `pow_expr "^" primary \| primary` | `primary , { "^" , primary }` |

Left-associativity survives the rewrite because the loop body does
`node = BinOp(op, node, right)` — the accumulated tree becomes the **left** child.
Worth adding: had d1 been even, `pow_expr` would be right-associative and would
need *no* rewrite, since right recursion is fine for recursive descent.

**AST design.** `minilang_kit/ast_nodes.py`: `Num`, `Bool`, `Var`, `BinOp`, `Not`,
`Let`, `If`, `FunDef`, `Call`, plus `Max` for construct B. One `BinOp` class
carrying an operator string rather than a class per operator — trade-off for
Section 6. Every node has `sexp()`, so the `ast` command is one call.

**Syntax errors.** `ParseError(line, col, expected)` prints the one required line.
Positions come from the lexer, which tracks 1-based line and column; `expect()`
raises at the position of the *offending* token, not the one before it. Evidence:
`11_parse_error_missing_then.ml` → `PARSE ERROR at 3:10: expected then`;
`12_parse_error_unclosed.ml` → `PARSE ERROR at 3:16: expected )`. Comment lines
count toward line numbers, which is why the public test expects line 3.

---

## Section 4 — Static semantics (Task 3)

Attribute grammar: Appendix A. Point out that `type_of(node, env)` in
`minilang_kit/typechecker.py` *is* the attribute grammar — the `env` parameter is
the inherited attribute, the return value is the synthesised one, and each
`isinstance` case is one row of the table.

Rules worth singling out:

- `if` passes the same `env` to all three children and requires both branches to
  have equal types, returning that type.
- `let fun` builds two different child environments, `env ⊕ {x ↦ int}` for the body
  and `env ⊕ {f ↦ int -> int}` for the rest — which is precisely why functions are
  not recursive.

Error evidence: `public/04` (if branches `int` vs `bool`), `09` (undefined
variable), `10` (bool argument to an int function), `17` (`%` on a bool),
`20` (`max` on a bool).

---

## Section 5 — Dynamic semantics (Task 4)

Rules: Appendix B. `evaluate(node, env, scope)` in `minilang_kit/interpreter.py`.

Static vs dynamic, with your two programs:

| Program | static | dynamic | Why |
|---|---|---|---|
| `06_scope_offset.ml` | 105 | 6 | `shift` is defined while `base = 100`, then `base` is rebound to `1` before the call |
| `07_scope_threshold.ml` | 2 | 1 | `limit` is rebound from 10 to 3, which flips the `if` inside `ok` for the argument 5 |

Explain each *with reference to the environment at the call*, as the brief asks —
the derivation for `06` is written out at the end of Appendix B. The whole
difference is one line of code, `outer = fn.env if scope == "static" else env`.

Run-time errors: `08` division by zero, `16` modulo by zero, and a negative
exponent in `^`. Also worth a sentence: these show that passing the type checker
does not make a program safe.

---

## Section 6 — Design trade-offs and limitations (Task 5)

Pick three or four and tie each to a specific part of the code, then one
limitation and the fix.

1. **Recursive descent against a parser generator.** Precedence lives in the order
   of the call chain, which is easy to read and lets errors be reported at the
   exact token; but a precedence change means editing several methods, where a
   generator (ANTLR, Lark) would take a grammar file. The brief forbids generators,
   so this is a comparison, not a choice you made.
2. **One `BinOp` with an operator string** against a class per operator. Fewer
   classes and a single `sexp()`; the cost is that an invalid operator string is
   only caught later, in the type checker.
3. **Fail-fast type checking.** The output format is one line, so stopping at the
   first error is the simplest thing that matches it; the cost is that a user
   fixing a program sees one error per run.
4. **Environments as copied dicts** (`{**env, name: value}`) rather than a mutable
   scope stack. Copying makes closures correct for free — a closure cannot see a
   later rebinding — and reduces the static/dynamic difference to one line. Cost is
   O(n) per binding, irrelevant at this scale.
5. **Type checking is always lexical**, even under `--scope=dynamic`, because
   `check` takes no scope flag. Consequence worth stating honestly:
   `let fun f(x) = x + y in let y = 5 in f(1)` is rejected even though it would run
   under dynamic scoping.
6. **The variant is data, not code** — `variant.txt` is read at run time and
   `minilang_kit/variant.py` resolves it, so `^` associativity and the two extra
   constructs are decided in one place.

**Limitation to fix next.** The strongest candidate is that functions cannot
recurse: `let fun` deliberately leaves `f` out of its own body's environment, so
factorial cannot be written. The fix is small and concrete — add `f ↦ int -> int`
to the body's environment in the type checker, and make the closure's stored
environment include the closure itself under static scoping. Say why you'd do that
rather than, say, adding multiple parameters.

---

## Section 7 — Individual contributions

Not counted in the page limit, and must be agreed by both of you; it is checked
against the commit history and the video, so it needs to be accurate rather than
even. Table of member → tasks, files, report sections, estimated % share.

The brief suggests each member leads one construct all the way through (grammar,
parser, type rules, interpreter, tests). With your variant that is `%` for one of
you and `max` for the other.

---

## Appendices

| | Contents | Status |
|---|---|---|
| A | Attribute grammar, Production / Semantic rules table | `docs/appendix_a_attribute_grammar.md` |
| B | Big-step rules for `let`, `if`, application, as inference rules | `docs/appendix_b_operational_semantics.md` |
| C | Every test: program, command, actual output | `results.txt` — 147/147 across 47 programs |
| D | Full grammar and the three parse trees | `grammar.ebnf`, `parse_tree.txt` |
