# Report draft — structure, verified facts and writing prompts

Fill-in scaffold for `report.pdf`. Everything factual below has been checked
against the repository at the time of writing. The prose is deliberately left to
you: the brief requires that every sentence of the report is the group's own, and
the viva asks each member to explain the parts their partner led. Each
*Write:* bullet is roughly one sentence or one short paragraph.

**Page budget — 6 pages total** for Sections 1–6. The title page, Section 7 and
the appendices are excluded. Suggested split:

| Section | Pages | Marks |
|---|---|---|
| 1 Variant | 0.3 | — |
| 2 Syntax | 1.2 | 18 |
| 3 Parser | 1.3 | 22 |
| 4 Static semantics | 1.0 | 18 |
| 5 Dynamic semantics | 1.3 | 22 |
| 6 Trade-offs | 0.7 | 10 |

Sections 2–6 each need a `Contributors:` line directly under the heading.

---

## Title page

| Field | Value |
|---|---|
| Member 1 | Shani Alwis — 25440591 — _email TODO_ |
| Member 2 | Kasundi Bandaranayake — 25440642 — kasundi.bandaranayake@ifs.com |
| d1, d2 | 1, 2 |
| Construct A | modulo `e1 % e2` |
| Construct B | built-in `max(e1, e2)` |
| Git repository URL | **TODO** |
| Commit hash of the `final` tag | **TODO** — tag first, then `git rev-parse final` |
| Unlisted YouTube URL | **TODO** — also `README.md` line 13 and `links.txt` |

---

## Section 1 — Variant

*Contributors: both members.*

State as a short table, no prose needed beyond a sentence or two:

| | |
|---|---|
| Index numbers | 25440591 (smaller → d1), 25440642 (larger → d2) |
| d1, d2 | 1, 2 |
| Rule 1 | d1 is odd → `^` is **left**-associative → `2 ^ 3 ^ 2` = 64 |
| Construct A (d1 = 1) | modulo `e1 % e2` — same level and associativity as `* /`; int × int → int |
| Construct B (d2 = 2) | built-in `max(e1, e2)` — call syntax; int × int → int |

Rows 1 and 2 of the digit table differ, so no wrap-around was needed.

The three test sentences, with the values `verify_task1.py` confirms independently
of the interpreter:

    2 ^ 3 ^ 2 - 4 - 1 * 1   = 59
    7 % 3 * 2 + 1           = 3
    max(1 + 2, 3) * 2       = 6

---

## Section 2 — Syntax (Task 1)

*Contributors: Shani Alwis (grammar, parse trees).*

Reproduce the key productions from `grammar.ebnf` — the precedence chain plus the
two variant rules — and point to Appendix D for the full grammar and the three
parse trees.

> **Correction to carry into the write-up.** `docs/report_notes.md` argues
> unambiguity using EBNF repetition forms such as `pow_expr = primary , { "^" ,
> primary }`. That is the *parser's* shape, not the grammar's: `grammar.ebnf`
> states these levels with left recursion (`PowerExpr = PowerExpr, "^", Primary |
> Primary`). Section 2 must match `grammar.ebnf`, so make the argument about the
> left-recursive productions — the repetition forms belong in Section 3 as the
> rewrite. Only `CompareExpr` is already in the optional-single form in both.

Key productions to quote:

    Expr        = OrExpr ;
    OrExpr      = OrExpr, "or", AndExpr | AndExpr ;
    AndExpr     = AndExpr, "and", NotExpr | NotExpr ;
    NotExpr     = "not", NotExpr | CompareExpr ;
    CompareExpr = AddExpr, [("<" | "=="), AddExpr] ;
    AddExpr     = AddExpr, ("+" | "-"), MulExpr | MulExpr ;
    MulExpr     = MulExpr, ("*" | "/" | "%"), PowerExpr | PowerExpr ;
    PowerExpr   = PowerExpr, "^", Primary | Primary ;
    MaxExpr     = "max", "(", Expr, ",", Expr, ")" ;

**Why it is unambiguous — write one short paragraph or a bullet each:**

- *Write:* one nonterminal per precedence level, each defined only in terms of the
  next tighter level (`Expr → OrExpr → AndExpr → NotExpr → CompareExpr → AddExpr →
  MulExpr → PowerExpr → Primary`), so the level at which any operator attaches is
  forced — there is no rule that lets `+` attach above `or`, for example.
- *Write:* left recursion is what encodes left associativity, and it admits only
  one grouping: in `AddExpr = AddExpr, ("+"|"-"), MulExpr`, the **right** operand
  is the tighter nonterminal `MulExpr`, which cannot derive a further `+`, so
  `1 - 2 - 3` has the single derivation `(1 - 2) - 3`. Same shape for `MulExpr`,
  which is why `%` sits at exactly the level of `*` and `/`.
- *Write:* `PowerExpr = PowerExpr, "^", Primary` makes `^` left-associative as d1 = 1
  (odd) requires, so `2 ^ 3 ^ 2` derives only as `(2 ^ 3) ^ 2` = 64. Contrast with
  the right-associative `Primary, "^", PowerExpr` that a d1-even group would write.
- *Write:* `CompareExpr` uses an **optional single** occurrence, so comparisons are
  non-associative. The stronger point worth making: `a < b < c` is not ambiguous,
  it has *no* derivation at all, and the parser rejects it with a dedicated message
  (`minilang_kit/parser.py:103-113`).
- *Write:* `NotExpr` is right-recursive and its two alternatives are told apart by
  the leading token, so no lookahead beyond one token is needed.
- *Write:* `LetExpr`, `FunExpr` and `IfExpr` are alternatives of `Primary` only,
  not of `Expr`. Listing them in both places would give two derivations for the
  same string; restricting them to `Primary` keeps one, while still allowing a
  binding wherever an operand may appear, as in `1 + (let x = 2 in x)`. The
  `else` branch is mandatory, so the dangling-else ambiguity cannot arise.
- *Write:* every alternative of `Primary` begins with a distinct token (integer,
  `true`, `false`, `let`, `if`, `max`, identifier, `(`); the only overlap is
  `Identifier` against `CallExpr = Identifier, "(", Expr, ")"`, settled with one
  token of lookahead.

---

## Section 3 — Parser (Task 2)

*Contributors: Kasundi Bandaranayake (lexer, parser, error reporting).*

**Left-recursive rules rewritten.** Five levels in `grammar.ebnf` have the shape
`A = A op B | B`, which recursive descent cannot handle — the first alternative
would recurse on `A` without consuming a token. Each became a loop:

| Grammar production (`grammar.ebnf`) | Parser method (`minilang_kit/parser.py`) |
|---|---|
| `OrExpr = OrExpr, "or", AndExpr \| AndExpr` | `parse_or` — `node = parse_xor()`, then `while match("or")` |
| `AndExpr = AndExpr, "and", NotExpr \| NotExpr` | `parse_and` — loop over `parse_not()` |
| `AddExpr = AddExpr, ("+"\|"-"), MulExpr \| MulExpr` | `parse_add` — loop over `parse_mul()` |
| `MulExpr = MulExpr, ("*"\|"/"\|"%"), PowerExpr \| PowerExpr` | `parse_mul` — loop over `parse_neg()`, operator set from the variant |
| `PowerExpr = PowerExpr, "^", Primary \| Primary` | `parse_pow` — `while check("^")` over `parse_primary()` |

- *Write:* left-associativity survives the rewrite because each loop body does
  `node = BinOp(op, node, right)` — the tree accumulated so far becomes the **left**
  child, which is exactly the left-recursive derivation built bottom-up.
- *Write:* `NotExpr` and `CompareExpr` needed no rewrite: the first is
  right-recursive, the second has at most one operator. `parse_cmp` enforces
  non-associativity explicitly by raising if a second comparison operator follows.
- *Write (good viva material):* had d1 been even, `parse_pow` would recurse on the
  right instead of looping — the method keeps both branches behind `self.pow_right`,
  so a single digit in `variant.txt` chooses between them.

**AST design.** `minilang_kit/ast_nodes.py` defines `Num`, `Bool`, `Var`, `BinOp`,
`Not`, `Let`, `If`, `FunDef`, `Call`, plus `Neg` and `Max` for the two
construct-specific nodes (`Max` is ours; `Neg` is unused under d1 = 1, d2 = 2).

- *Write:* one `BinOp` class carrying an operator string rather than a class per
  operator, and why — keep this short here, the trade-off belongs in Section 6.
- *Write:* every node implements `sexp()`, so the `ast` command is a single call
  and the printed form cannot drift from the tree that is type-checked and run.

**Syntax errors.** `ParseError(line, col, expected)` prints exactly one line in the
required format. Positions come from the lexer, which tracks 1-based line and
column, and `expect()` raises at the *offending* token rather than the one before it.

Verified evidence to quote:

    $ python3 minilang.py ast tests/mine/11_parse_error_missing_then.ml
    PARSE ERROR at 3:10: expected then

    $ python3 minilang.py ast tests/mine/12_parse_error_unclosed.ml
    PARSE ERROR at 3:16: expected )

- *Write:* comment lines count toward line numbers, which is why the public parse-
  error test reports line 3.

---

## Section 4 — Static semantics (Task 3)

*Contributors: Shani Alwis (attribute grammar, type checker).*

Point at Appendix A and make the connection explicit:

- *Write:* the checker in `minilang_kit/typechecker.py` **is** the attribute
  grammar — the `env` parameter is the inherited attribute (Γ in Appendix A), the
  return value is the synthesised `type` attribute, and each case of the traversal
  is one row of the Appendix A table.
- *Write:* `if` passes the same Γ unchanged to all three children, requires the
  condition to be `bool` and both branches to have the **same** type, and
  synthesises that type. (This is also video requirement 5, so make it clear.)
- *Write:* `let` type-checks `e1` in Γ and `e2` in `Γ[x : e1.type]`, so a binding
  is not visible in its own value and shadowing works by extension of a copy.
- *Write:* `let fun f(x) = e1 in e2` builds two **different** child environments —
  `Γ[x : int]` for the body and `Γ[f : int→int]` for the rest — which is precisely
  why functions cannot be recursive. Tie this to the limitation in Section 6.
- *Write:* both variant constructs are int × int → int and so are `%` and `max`
  rows of the table; `%` on a bool and `max` on a bool are both caught.

Verified error evidence (one line each, from `results.txt`):

| Test | `check` output |
|---|---|
| `tests/public/04_type_error.ml` | branches of `if` disagree (int vs bool) |
| `tests/mine/09_type_error_undefined.ml` | undeclared variable |
| `tests/mine/10_type_error_fun_arg.ml` | bool argument to an int → int function |
| `tests/mine/17_mod_type_error.ml` | `%` applied to a bool |
| `tests/mine/20_max_type_error.ml` | `max` applied to a bool |
| `tests/task3/19_comparison_error.ml` | `TYPE ERROR: left operand of '==': expected int, got bool` |
| `tests/task3/20_recursion_error.ml` | `TYPE ERROR: undeclared function 'f'` |

Copy the exact message strings out of `results.txt` when you write this up.

---

## Section 5 — Dynamic semantics (Task 4)

*Contributors: Kasundi Bandaranayake (interpreter, scoping, run-time errors).*

Refer to the rules in Appendix B rather than restating them.

- *Write:* `evaluate(node, env, scope)` in `minilang_kit/interpreter.py` implements
  the judgement `ρ ⊢ e ⇓ v` one rule per case; values are Python ints, bools and
  `Closure` objects.
- *Write:* environments are copied dicts (`{**env, name: value}`), never mutated,
  so a binding cannot leak out of the expression it belongs to.
- *Write:* `if` evaluates the condition and then only the taken branch, matching
  E-IfTrue / E-IfFalse — evidence `tests/mine/22_lazy_if.ml`; `and` / `or`
  short-circuit — evidence `tests/mine/21_short_circuit.ml`.

**Static against dynamic scoping** — both verified just now:

| Program | static | dynamic |
|---|---|---|
| `tests/mine/06_scope_offset.ml` | 105 | 6 |
| `tests/mine/07_scope_threshold.ml` | 2 | 1 |
| `tests/public/03_scoping.ml` (the brief's example) | 7 | 0 |

    let base = 100 in            let limit = 10 in
    let fun shift(n) = n + base in   let fun ok(n) = if n < limit then 1 else 0 in
    let base = 1 in              let limit = 3 in
    shift(5)                     ok(5) + ok(2)

- *Write (06):* explain **with reference to the environment at the call**, as the
  brief demands — the closure built by E-FunStatic stores ρ₁ = {base ↦ 100}, so the
  body runs in ρ₁ ⊕ {n ↦ 5} and gives 105; under E-FunDynamic nothing is stored and
  the body runs in the environment at the call, where line 3 has rebound base to 1,
  giving 6. The worked derivation is at the end of Appendix B.
- *Write (07):* the same mechanism changing *which branch of an `if` is taken* —
  statically `limit` is 10 so both `ok(5)` and `ok(2)` return 1 (total 2);
  dynamically `limit` is 3 at the call, so `ok(5)` returns 0 and only `ok(2)`
  returns 1 (total 1).
- *Write:* the whole difference is one line, `outer = fn.env if scope == "static"
  else env` (`minilang_kit/interpreter.py:117`), with the matching choice at
  definition time, `dict(env) if scope == "static" else None`.

**Run-time errors.** `tests/mine/08_runtime_div_zero.ml` (division by zero),
`tests/mine/16_mod_by_zero.ml` (modulo by zero), and a negative exponent in `^`:

    RUNTIME ERROR: division by zero
    RUNTIME ERROR: modulo by zero

- *Write:* one sentence making the point that these programs pass `check` — type
  correctness does not imply a program cannot fail at run time.
- *Write:* integer division rounds **toward zero** (`tests/mine/02`), and `%` takes
  the sign of the left operand (`tests/mine/15`), so `(0 - 7) / 2 = -3` and
  `(0 - 7) % 2 = -1` — Python's `//` and `%` would give -4 and 1, so this is
  implemented explicitly.

---

## Section 6 — Design trade-offs and limitations (Task 5)

*Contributors: both members.*

Pick three or four, each tied to a named part of the code, then one limitation and
its fix. Candidates, strongest first:

1. **Recursive descent against a parser generator.** Precedence lives in the order
   of the call chain (`parse_or → parse_xor → parse_and → parse_not → parse_cmp →
   parse_add → parse_mul → parse_neg → parse_pow → parse_primary`), which reads
   directly as the grammar and lets an error be reported at the exact token; the
   cost is that a precedence change means editing several methods, where ANTLR or
   Lark would take the change in one grammar file. The brief forbids generators, so
   present this as a comparison, not as a choice you made.
2. **The variant is data, not code.** `variant.txt` is read at run time and
   `minilang_kit/variant.py` resolves it, so `^` associativity and the two extra
   constructs are decided in one place; `parse_pow`, `parse_mul`, `parse_neg` and
   `parse_xor` all branch on that one object. Cost: branches for constructs this
   group does not use stay in the code.
3. **One `BinOp` with an operator string** against a class per operator. Fewer
   classes and a single `sexp()` implementation; the cost is that an invalid
   operator string is only caught later, in the type checker.
4. **Environments as copied dicts** rather than a mutable scope stack. Copying makes
   closures correct for free and reduces the static/dynamic difference to one line;
   cost is O(n) per binding, irrelevant at this scale.
5. **Fail-fast type checking.** The required output is one line, so stopping at the
   first error is the simplest thing that matches it; the cost is one error per run
   for someone fixing a program.
6. **Type checking is always lexical**, even under `--scope=dynamic`, because
   `check` takes no scope flag. State the consequence honestly:
   `let fun f(x) = x + y in let y = 5 in f(1)` is rejected even though it would run
   under dynamic scoping.

**Limitation to fix next** — *Write:* functions cannot recurse, because `let fun`
deliberately leaves `f` out of its own body's environment, so factorial cannot be
written. The fix is concrete and small: add `f ↦ int → int` to the body's
environment in the type checker, and make the closure's stored environment contain
the closure itself under static scoping. Say why you would do that rather than, say,
adding multiple parameters.

---

## Section 7 — Individual contributions

Not counted in the page limit. Must be agreed by both members; it is checked against
the commit history and the video, so make it accurate rather than even. Evidence
from `git log` (32 commits at the time of writing):

| Member | Commits | Tasks led | Main files | Report sections |
|---|---|---|---|---|
| Shani Alwis (25440591) | 13 | Task 1 (syntax), Task 3 (static semantics) | `grammar.ebnf`, `parse_tree.txt`, `variant.txt`, `verify_task1.py`, `minilang_kit/typechecker.py`, `tests/task3/*`, `docs/appendix_a_attribute_grammar.md` | 2, 4, Appendix A, Appendix D |
| Kasundi Bandaranayake (25440642) | 19 | Task 2 (lexer and parser), Task 4 (dynamic semantics) | `minilang_kit/lexer.py`, `minilang_kit/parser.py`, `minilang_kit/interpreter.py`, `minilang_kit/variant.py`, `minilang.py`, `tests/mine/*`, `results.txt`, `docs/appendix_b_operational_semantics.md` | 3, 5, Appendix B, Appendix C |

Percentage shares are left blank on purpose — agree them between yourselves.

- *Note:* the brief's suggested split is one **construct** each through all tasks
  (`%` for one member, `max` for the other). This group split by **task** instead,
  which is allowed; say so in one sentence so the marker is not looking for a split
  that is not there.

### Optional: commit evidence, grouped by work area

Section 7 is not page-limited, so a compact map from commits to work strengthens the
table above — and it is the thing to revise from before the viva, where each member
must explain the parts the other led. Group the commits; do **not** list all 32
individually, which repeats what `git log` already shows the marker.

**Shani Alwis — 13 commits**

| Work area | Commits |
|---|---|
| Variant and Task 1 set-up | `768b110` define d1 = 1, d2 = 2 · `613f57d` `verify_task1.py` arithmetic check · `a5e8b6f` the three parse trees |
| EBNF grammar | `4b1d449`, `d37bc14`, `95a8c35` — successive completions of `grammar.ebnf` |
| Type checker and attribute grammar | `8b844fd` the checker · `8d7a176` Appendix A · `32d60a9` split `ast` and `check` into independent commands |
| Task 3 tests and evidence | `fe53f47` 20 static-semantics tests · `c6fa4cc`, `45df81d`, `d6268eb` recorded results |

**Kasundi Bandaranayake — 19 commits**

| Work area | Commits |
|---|---|
| Repository set-up | `414e566` initial · `a435f0e` starter kit and the five public tests · `f52e02f`, `1950a54` README |
| Task 1 support | `98ed4f1` resolve the variant from `variant.txt` · `8373185` reconcile grammar with parser · `939fece` bracketed parse trees |
| Lexer and parser | `b065a44` recursive-descent parser · `fb7d5ef` reserve `max` · `3a6cd0e` precedence and parse-error tests · `65b32c8` per-token cost · `1a978a8` short-circuit and lazy-`if` tests |
| Interpreter and scoping | `3a29458` interpreter with both scoping modes · `8f2d803` evaluation, scoping and run-time error tests |
| Results and appendices | `457fd34` fold results into `results.txt` · `0995ef0` align type-error expectations · `18cac53` Appendix B and report notes · `7587b27` all 47 programs · `c9584c5` Task 3 `# expect` lines |

---

## Appendices

| | Contents | Source | Status |
|---|---|---|---|
| A | Attribute grammar, Production / Semantic rules | `docs/appendix_a_attribute_grammar.md` | ready — paste the table |
| B | Big-step rules for `let`, `if`, application | `docs/appendix_b_operational_semantics.md` | ready — includes the worked `06` derivation |
| C | Every test: program, command, actual output | `results.txt` | 147/147 across 47 programs |
| D | Three parse trees + full grammar | `parse_tree.txt`, `grammar.ebnf` | ready |

Appendix C is long. Either paste `results.txt` whole, or group it by test directory
(`tests/public`, `tests/mine`, `tests/task3`) with the pass line at the end — but
every program in `tests/` and every public test must appear, with the command and
its actual output.

---

## Pre-submission checklist

- [ ] GitHub repository named `25440591_25440642_MCS2301`, both members collaborators
- [ ] YouTube URL in the report title page, `README.md` and `links.txt`
- [ ] `git tag final` on the last commit before the deadline; hash on the title page
- [ ] Re-run `python3 run_tests.py` and re-commit `results.txt` if anything changed
- [ ] Report ≤ 6 pages for Sections 1–6; contributor line under each of 2–6
- [ ] ZIP `25440591_25440642_MCS2301.zip` with `report.pdf`, `slides.pptx`, `links.txt`
- [ ] Repository public within 24 hours after the deadline, for one week
- [ ] **Known gap:** the brief asks for at least 8 commits *spread over at least two
      weeks*. There are 32 commits but every one is dated 2026-12-24. History must
      not be rewritten or backdated, so the only honest remedy is to spread the
      remaining work — report write-up, video, final tag — over the days still
      available, and not to claim a longer span anywhere in the report.
