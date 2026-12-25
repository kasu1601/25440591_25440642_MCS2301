# Report draft — structure, verified facts and writing prompts

Working document for `report.pdf`. Everything factual below has been checked
against the repository at the time of writing.

**Sections 3 (Task 2) and 5 (Task 4) are written out in full prose** and are the
Kasundi-led sections; they are meant to be read, revised in your own voice and
then pasted into the report. Sections 2, 4 and 6 are still scaffolds of *Write:*
bullets, each bullet roughly one sentence or one short paragraph. Keep in mind
that the brief requires every sentence of the report to be the group's own and
that the viva asks each member to explain the parts their partner led, so read
Sections 3 and 5 critically rather than taking them as final.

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
parse trees. The brief is inconsistent about where the parse trees belong: page 4
asks for them in Section 2, pages 5–7 put them in Appendix D. Putting them in
Appendix D with a pointer from Section 2 satisfies both readings and costs no
space against the 6-page limit.

> **Make the unambiguity argument from the left-recursive productions.**
> `grammar.ebnf` states the precedence levels with left recursion (`PowerExpr =
> PowerExpr, "^", Primary | Primary`), so Section 2 has to argue from that form.
> The EBNF repetition forms — `primary, { "^", primary }` and the like — are the
> *parser's* shape, not the grammar's, and belong in Section 3 as the rewrite.
> Only `CompareExpr` is already in the optional-single form in both.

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

### 3.1 Lexical analysis

`minilang_kit/lexer.py` turns the source text into a list of `Token` records, each
holding a kind (`INT`, `IDENT`, `KEYWORD`, `OP` or `EOF`), the text that produced
it, and a 1-based line and column. Whitespace separates tokens and is then
discarded, and a `#` begins a comment that runs to the end of the line; the
newline ending the comment is still counted, so commented lines continue to
contribute to the line numbers that a parse error reports. Integers and
identifiers are read by longest match, and a word becomes a `KEYWORD` only if it
appears in `KEYWORDS` or in `VARIANT_KEYWORDS`. Because construct B of our variant
is `max`, that word is placed in `VARIANT_KEYWORDS` and so is reserved:
`let max = 1 in max` is rejected with `PARSE ERROR at 1:5: expected a variable
name` rather than quietly shadowing the built-in. Operators are matched two
characters before one, so a two-character operator is never split into two
single-character tokens. The lexer recognises the operators of every variant,
including the `<=` and `!=` that our variant does not use; such a token is
produced, but no production consumes it, so `1 <= 2` is rejected by the parser as
`PARSE ERROR at 1:3: expected end of input`.

### 3.2 Left-recursive rules rewritten

Five productions in `grammar.ebnf` have the shape `A = A op B | B`. Recursive
descent cannot implement that form directly, because the method for `A` would
begin by calling itself without first consuming a token and would never
terminate. Each of the five was rewritten as the equivalent EBNF repetition
`A = B, { op, B }` and implemented as a loop:

| Grammar production (`grammar.ebnf`) | Rewritten as | Parser method (`minilang_kit/parser.py`) |
|---|---|---|
| `OrExpr = OrExpr, "or", AndExpr \| AndExpr` | `AndExpr, { "or", AndExpr }` | `parse_or` — `node = parse_xor()`, then `while match("or")` |
| `AndExpr = AndExpr, "and", NotExpr \| NotExpr` | `NotExpr, { "and", NotExpr }` | `parse_and` — loop over `parse_not()` |
| `AddExpr = AddExpr, ("+"\|"-"), MulExpr \| MulExpr` | `MulExpr, { ("+"\|"-"), MulExpr }` | `parse_add` — loop over `parse_mul()` |
| `MulExpr = MulExpr, ("*"\|"/"\|"%"), PowerExpr \| PowerExpr` | `PowerExpr, { ("*"\|"/"\|"%"), PowerExpr }` | `parse_mul` — loop over `parse_neg()`, operator set taken from the variant |
| `PowerExpr = PowerExpr, "^", Primary \| Primary` | `Primary, { "^", Primary }` | `parse_pow` — `while check("^")` over `parse_primary()` |

Left associativity survives the rewrite because every loop body assigns
`node = BinOp(op, node, right)`: the tree accumulated so far becomes the **left**
child of the new node, which is the shape the left-recursive production derives,
built bottom-up. `tests/mine/01_precedence.ml` confirms the whole chain —
`1 + 2 * 3 ^ 2 - 20 / 3` parses as `(- (+ 1 (* 2 (^ 3 2))) (/ 20 3))`, so `^` binds
tighter than `*` and `/`, those tighter than `+` and `-`, and the two additive
operators group to the left. `parse_xor` sits between `parse_or` and `parse_and`
for the variants that have `xor`; under d1 = 1, d2 = 2 it passes straight through.

Two levels needed no rewrite. `NotExpr = "not", NotExpr | CompareExpr` is
right-recursive, which recursive descent handles directly, and its two
alternatives are told apart by the leading token. `CompareExpr = AddExpr,
[("<" | "=="), AddExpr]` allows at most one operator, so `parse_cmp` reads one
comparison and then checks explicitly whether a second follows; if one does it
raises instead of looping (`parser.py:103-113`). Non-associativity is therefore
enforced by the parser rather than left to precedence, and the message says so:
`1 < 2 < 3` gives `PARSE ERROR at 1:7: expected an operator other than a
comparison (comparisons are non-associative)`.

Associativity of `^` is the one place where the variant changes the control flow
rather than the operator set, and `parse_pow` carries both forms behind the
`self.pow_right` flag that `minilang_kit/variant.py` derives from d1. With the flag
false, as d1 = 1 requires, the method loops over `parse_primary` and folds to the
left, so `2 ^ 3 ^ 2` is `(^ (^ 2 3) 2)` = 64; with the flag true it recurses on
itself instead and the same source gives `(^ 2 (^ 3 2))`. A single digit in
`variant.txt` therefore chooses between left- and right-associative
exponentiation, and a d1-even group would need no rewrite at this level at all,
since right recursion is what recursive descent wants.

### 3.3 AST design

`minilang_kit/ast_nodes.py` defines `Num`, `Bool`, `Var`, `BinOp`, `Not`, `Let`,
`If`, `FunDef` and `Call`, together with `Max` for construct B; `Neg` belongs to
the unary-minus variant and is unused under d1 = 1, d2 = 2. All binary operators
share one `BinOp` class that stores the operator as a string rather than having a
class per operator. The ten operators then need one constructor and one printer
between them instead of ten of each, and the parser loops can build a node without
knowing which operator they have just read. The cost is that nothing in the AST
restricts that string to a legal operator, so such a mistake would only surface in
the type checker; Section 6 returns to the trade-off.

Every node implements `sexp()`, which returns the S-expression the `ast` command
has to print — `(+ 1 2)`, `(let x e1 e2)`, `(call f e)` and so on. Printing is
therefore a single call on the root node, and the printed form is derived from the
same tree that the type checker and the interpreter consume, so the three cannot
drift apart. Construct A prints through `BinOp` and construct B through `Max`:
`7 % 3 * 2 + 1` is `(+ (* (% 7 3) 2) 1)` and `max(1 + 2, 3) * 2` is
`(* (max (+ 1 2) 3) 2)` (`tests/mine/14_mod_sentence.ml`, `18_max_sentence.ml`).

### 3.4 Syntax errors

`ParseError(line, col, expected)` in `minilang_kit/errors.py` formats exactly the
one line the brief requires, `PARSE ERROR at <line>:<col>: expected <what>`. The
positions are the ones the lexer attached to the tokens, and `expect()` raises at
the **offending** token rather than at the token before it, so the column points at
the text that has to change. Where a bare token name would be unhelpful the call
supplies a phrase instead — `end of input`, `a variable name`, `a parameter name`,
`an expression` — so the message names what the grammar expected at that point.

    $ python3 minilang.py ast tests/mine/11_parse_error_missing_then.ml
    PARSE ERROR at 3:10: expected then

    $ python3 minilang.py ast tests/mine/12_parse_error_unclosed.ml
    PARSE ERROR at 3:16: expected )

In the first program the condition of the `if` is followed straight by `10`, and
column 10 is where `then` should have been. In the second the bracket opened on
line 3 is never closed, so the error is raised at `in`, the first token that cannot
continue the parenthesised expression. Both programs open with two comment lines,
which is why the errors are reported on line 3: the comments are discarded, but the
lines they occupy are still counted.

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

The big-step rules this section refers to are set out in full in Appendix B. What
follows explains how `minilang_kit/interpreter.py` realises them, and what the two
scoping modes actually do differently.

### 5.1 The evaluator

`evaluate(node, env, scope)` implements the judgement ρ ⊢ e ⇓ v directly: `node` is
e, `env` is ρ, and the return value is v. The function is a sequence of cases, one
per rule, so each branch of the code can be read against the corresponding
inference rule. Values are Python integers, Python booleans and `Closure` objects,
a closure recording the parameter name, the body and — under static scoping — the
environment in which the function was defined (`interpreter.py:17-23`). Since
Python prints its booleans as `True` and `False`, `format_value` (`:123-127`)
converts them to the `true` and `false` the output format requires.

Environments are ordinary dictionaries, and they are **copied rather than
mutated**. `let` evaluates its value expression in the current environment and
then evaluates its body in `{**env, node.name: value}` (`:105`); `let fun` does the
same with the closure it has just built (`:110`). Two properties follow with no
further mechanism. A binding cannot escape the expression it belongs to, because
the caller still holds the dictionary it passed in; and shadowing is nothing more
than a later key winning in a fresh copy, which is what
`tests/mine/03_shadowing.ml` records. Evaluating the value before extending the
environment is also what makes a `let`-bound name invisible inside its own
definition, exactly as E-Let specifies.

The interpreter is lazy in precisely the places where the rules provide no premise
for the unevaluated subexpression. For `if`, the condition is evaluated, one
branch is selected, and only then is that branch evaluated (`:99-101`), which is
E-IfTrue and E-IfFalse. For `and` and `or`, `_binop` intercepts the operator
before either operand is touched (`:32-38`); every other operator falls through to
the common path, which evaluates both operands first. Section 5.3 gives the
evidence that this is observable behaviour and not merely an implementation
detail.

### 5.2 Static against dynamic scoping

The `--scope` flag changes exactly one thing: the environment in which the body of
a function is evaluated at a call. Under static scoping that is the environment in
which the function was **defined**, which E-FunStatic stores in the closure; under
dynamic scoping it is the environment in force **at the call**, so E-FunDynamic
stores no environment at all. Everything else — the argument, the arithmetic, the
branch selection — is shared between the two modes. The three programs below were
re-verified on 2026-12-26 and differ only through that one choice.

| Program | static | dynamic |
|---|---|---|
| `tests/mine/06_scope_offset.ml` | 105 | 6 |
| `tests/mine/07_scope_threshold.ml` | 2 | 1 |
| `tests/public/03_scoping.ml` (the brief's example) | 7 | 0 |

**`06_scope_offset.ml`** is the base case.

    let base = 100 in
    let fun shift(n) = n + base in
    let base = 1 in
    shift(5)

Write ρ₁ = {base ↦ 100} for the environment in which `shift` is defined, and ρ₃ for
the environment at the call, in which line 3 has rebound `base` to 1. Under static
scoping, E-FunStatic stores ρ₁ in the closure, so E-AppStatic evaluates the body
`n + base` in ρ₁ ⊕ {n ↦ 5}, where `base` is still 100, and the result is **105**.
Under dynamic scoping, E-FunDynamic stores nothing, so E-AppDynamic evaluates the
same body in ρ₃ ⊕ {n ↦ 5}, the environment at the call, where `base` is 1, and the
result is **6**. The text of the function is identical in both runs; only the
environment chosen for its body differs. The derivation is written out step by step
at the end of Appendix B.

**`07_scope_threshold.ml`** shows the same mechanism deciding which branch of an
`if` is taken, which is the more convincing demonstration because the difference is
not merely arithmetic.

    let limit = 10 in
    let fun ok(n) = if n < limit then 1 else 0 in
    let limit = 3 in
    ok(5) + ok(2)

Statically, the closure holds {limit ↦ 10}, so both calls evaluate the body in the
defining environment: `ok(5)` tests 5 < 10 and yields 1, `ok(2)` tests 2 < 10 and
yields 1, and the total is **2**. Dynamically, both calls evaluate the body in the
environment at the call, where `limit` is 3: `ok(5)` tests 5 < 3 and yields 0, only
`ok(2)` yields 1, and the total is **1**. The same two calls to the same function
take different branches purely because of the environment their body is evaluated
in.

**`tests/public/03_scoping.ml`** is the example given in the brief.

    let rate = 3 in
    let fun scale(n) = n * rate in
    let rate = 10 in
    if scale(2) < 10 and not (rate == 0)
    then scale(2) + 1
    else 0

Statically, the closure holds {rate ↦ 3}, so `scale(2)` evaluates `n * rate` in the
defining environment and gives 6; 6 < 10 is true, `rate` at the `if` itself is 10
so `not (rate == 0)` is true, and the `then` branch gives 6 + 1 = **7**.
Dynamically, `scale(2)` evaluates its body in the environment at the call, where
`rate` is 10, so it gives 20; 20 < 10 is false and the result is **0**. The
program is also worth reading for a second reason: in the dynamic run the `and`
short-circuits on that false, so `not (rate == 0)` is never evaluated at all. One
program therefore demonstrates both the scoping rule and the short-circuit rule,
and shows that they interact.

The implementation difference is a single line. At a call, the environment the body
is evaluated in is chosen by

    outer = fn.env if scope == "static" else env          # interpreter.py:117

with the matching decision taken at definition time by

    dict(env) if scope == "static" else None              # interpreter.py:109

Under static scoping the closure carries a copy of its defining environment; under
dynamic scoping it carries `None` and the caller's environment is used instead. The
argument itself is evaluated in the environment at the call under both modes
(`:116`) — only the body's environment is in question. One further point: `--scope`
affects evaluation only. The `check` command takes no scope flag, so type checking
is always lexical; Section 6 states the consequence of that.

### 5.3 Laziness and short-circuit evaluation

| Program | static | dynamic | What it shows |
|---|---|---|---|
| `tests/mine/21_short_circuit.ml` | false | false | `false and 1 / 0 == 0` — the right operand is never evaluated, so the division by zero cannot happen |
| `tests/mine/22_lazy_if.ml` | 1 | 1 | `if true then 1 else 2 / 0` — the untaken branch is never evaluated |

Both programs contain a division by zero that would abort them under eager
evaluation, so the fact that each returns a value is itself the evidence that the
interpreter evaluates only what the premises of E-IfTrue and of the short-circuit
rules mention. Had either rule been implemented by evaluating both subexpressions
and then selecting, these two programs would report `RUNTIME ERROR: division by
zero` instead.

### 5.4 Run-time errors

MiniLang has three run-time errors, each arising where Appendix B states a side
condition for which no evaluation rule applies, and each has a test:

| Program | `check` | `run` (both scopes) |
|---|---|---|
| `tests/mine/08_runtime_div_zero.ml` | OK | `RUNTIME ERROR: division by zero` |
| `tests/mine/16_mod_by_zero.ml` | OK | `RUNTIME ERROR: modulo by zero` |
| `tests/mine/23_negative_exponent.ml` | OK | `RUNTIME ERROR: negative exponent` |

The `check` column is the point of the table: all three programs pass the type
checker. Type correctness does not make a program safe, because the three side
conditions — v₂ = 0 for `/` and for `%`, and v₂ < 0 for `^` — are properties of
values and not of types, and none of the three can be decided from the types alone.
In each test the offending value is computed rather than written literally, so a
checker could not fold it away: `08` divides by `n - 3` where `n` is 3, `16` takes
the remainder modulo `d - 3` where `d` is 3, and `23` raises 2 to `e` where `e` is
`0 - 1`.

Integer division is defined to round **toward zero**, which is not what Python's
`//` does, so `_idiv` (`interpreter.py:26-29`) divides the magnitudes and restores
the sign itself, and `%` is then defined from it as `a - b * _idiv(a, b)` (`:56`)
so that the remainder takes the sign of the left operand. The two tests record the
consequences: `tests/mine/02_division_toward_zero.ml` computes `(0 - 7) / 2` and
multiplies by 10, printing **-30**, where Python's own `//` would give -40, and
`tests/mine/15_mod_negative.ml` prints `(0 - 7) % 2` as **-1**, where Python gives
1.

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
from `git log` (34 commits at the time of writing):

| Member | Commits | Tasks led | Main files | Report sections |
|---|---|---|---|---|
| Shani Alwis (25440591) | 13 | Task 1 (syntax), Task 3 (static semantics) | `grammar.ebnf`, `parse_tree.txt`, `variant.txt`, `verify_task1.py`, `minilang_kit/typechecker.py`, `tests/task3/*`, `docs/appendix_a_attribute_grammar.md` | 2, 4, Appendix A, Appendix D |
| Kasundi Bandaranayake (25440642) | 21 | Task 2 (lexer and parser), Task 4 (dynamic semantics) | `minilang_kit/lexer.py`, `minilang_kit/parser.py`, `minilang_kit/interpreter.py`, `minilang_kit/variant.py`, `minilang.py`, `tests/mine/*`, `results.txt`, `docs/appendix_b_operational_semantics.md` | 3, 5, Appendix B, Appendix C |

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

**Kasundi Bandaranayake — 21 commits**

| Work area | Commits |
|---|---|
| Repository set-up | `414e566` initial · `a435f0e` starter kit and the five public tests · `f52e02f`, `1950a54` README |
| Task 1 support | `98ed4f1` resolve the variant from `variant.txt` · `8373185` reconcile grammar with parser · `939fece` bracketed parse trees |
| Lexer and parser | `b065a44` recursive-descent parser · `fb7d5ef` reserve `max` · `3a6cd0e` precedence and parse-error tests · `65b32c8` per-token cost · `1a978a8` short-circuit and lazy-`if` tests |
| Interpreter and scoping | `3a29458` interpreter with both scoping modes · `8f2d803` evaluation, scoping and run-time error tests |
| Results and appendices | `457fd34` fold results into `results.txt` · `0995ef0` align type-error expectations · `18cac53` Appendix B and report notes · `7587b27` all 47 programs · `c9584c5` Task 3 `# expect` lines |
| Report write-up | `e271da8` correct the report notes · `c9ee60a` the report draft scaffold |

---

## Appendices

| | Contents | Source | Status |
|---|---|---|---|
| A | Attribute grammar, Production / Semantic rules | `docs/appendix_a_attribute_grammar.md` | ready — paste the table |
| B | Big-step rules for `let`, `if`, application | `docs/appendix_b_operational_semantics.md` | ready — includes the worked `06` derivation |
| C | Every test: program, command, actual output | `results.txt` | 151/151 across 48 programs |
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
      weeks*. There are 34 commits, dated 2026-12-24 and 2026-12-25, with the report
      write-up landing on 2026-12-26 — a three-day span, not two weeks. History must
      not be rewritten or backdated, so the only honest remedy is to keep spreading
      the remaining work — report write-up, video, final tag — over the days still
      available, and not to claim a longer span anywhere in the report.
