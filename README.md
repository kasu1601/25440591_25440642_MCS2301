# MiniLang — 25440591_25440642_MCS2301

MCS2301 Principles of Programming Languages. Python 3.10 or later, standard
library only (no external packages, no parser generators).

## Group

| Member | Index number | Tasks |
|---|---|---|
| Shani Alwis | 25440591 | Task 1 (syntax), Task 3 (static semantics) |
| Kasundi Bandaranayake | 25440642 | Task 2 (lexer and parser), Task 4 (dynamic semantics) |

Video (unlisted YouTube): _TODO: paste URL before submitting_

## Variant

Taken from the last digit of each index number, smaller index first
(25440591 → d1, 25440642 → d2). The digits are in `variant.txt`.

| | Value |
|---|---|
| d1 | 1 |
| d2 | 2 |
| `^` associativity | **left** (d1 is odd), so `2 ^ 3 ^ 2` = 64 |
| Construct A (d1 = 1) | modulo `e1 % e2` — same level and associativity as `* /`, int × int → int |
| Construct B (d2 = 2) | built-in `max(e1, e2)` — call syntax, int × int → int |

Rows 1 and 2 of the digit table differ, so no wrap-around was needed.

The three Task 1 test sentences, whose parse trees are in `parse_tree.txt`:

    2 ^ 3 ^ 2 - 4 - 1 * 1        -> 59
    7 % 3 * 2 + 1                -> 3
    max(1 + 2, 3) * 2            -> 6

`verify_task1.py` checks those three values independently of the interpreter.

## Layout

| Path | Contents | Task |
|---|---|---|
| `minilang.py` | Command-line entry point | — |
| `minilang_kit/lexer.py` | Lexer, with line:column positions and `#` comments | 2 |
| `minilang_kit/ast_nodes.py` | AST nodes; `sexp()` prints the required S-expression | 2 |
| `minilang_kit/parser.py` | Recursive-descent parser | 2 |
| `minilang_kit/typechecker.py` | Type checker following the attribute grammar | 3 |
| `minilang_kit/interpreter.py` | Interpreter, static and dynamic scoping | 4 |
| `minilang_kit/variant.py` | Reads `variant.txt` and resolves d1/d2 to the variant rules | — |
| `minilang_kit/errors.py` | The three one-line error formats | — |
| `grammar.ebnf` | EBNF grammar, including both variant constructs | 1 |
| `parse_tree.txt` | Parse trees for the three test sentences, one per line | 1 |
| `verify_task1.py` | Independent arithmetic check of the three sentences | 1 |
| `tests/public/` | The five public test programs | — |
| `tests/group/` | Our 43 test programs, numbered 01–43 | 1–4 |
| `results.txt` | Actual output of every test; the source for Appendix C | — |

Neither the written report nor the slide content for the video is in this
repository; both are submitted as separate documents. What is here is the
implementation and the evidence they cite —
the grammar, the parse trees, the test programs and `results.txt`. Appendix A of
the report is the attribute grammar (Task 3), Appendix B the big-step
operational semantics (Task 4), Appendix C every test with its command and
output, and Appendix D the full EBNF grammar with the three parse trees
(Task 1).

Build step: none, this is a Python submission.

## Commands

    python minilang.py ast FILE                  # AST as one S-expression
    python minilang.py check FILE                # OK, or the type error
    python minilang.py run FILE --scope=static   # result under static scoping
    python minilang.py run FILE --scope=dynamic  # result under dynamic scoping

On a system where `python` is not aliased to Python 3, use `python3` instead;
`results.txt` was generated with `python3`.

For example, the scoping difference required by Task 4:

    python minilang.py run tests/group/06_scope_offset.ml --scope=static    # 105
    python minilang.py run tests/group/06_scope_offset.ml --scope=dynamic   # 6

## Running the tests

    python run_tests.py                  # every .ml file under tests/, writes results.txt
    python run_tests.py tests/public     # the public tests only

All 48 programs pass, for 145 expectations in total: 130 from the 43 programs
we wrote in `tests/group/` and 15 from the 5 public tests. A single program
usually carries evidence for several tasks at once — `13_pow_associativity.ml`
checks the Task 1 grammar's left-associative `^`, the Task 2 AST, the Task 3
type rule and the Task 4 value — so the programs are numbered in one sequence
rather than split by task. The `# expect` lines state which commands apply.

Each program states its expected output in `# expect` lines, one per command
that applies to it:

| Programs | Commands that apply |
|---|---|
| `group/01`–`08`, `13`–`16`, `18`–`19`, `21`–`29`, `43`, `public/01`–`03` | `ast`, `check`, `static`, `dynamic` |
| `group/09`–`10`, `17`, `20`, `30`–`40`, `public/04` | `ast`, `check` |
| `group/11`–`12`, `41`–`42`, `public/05` | `ast` |

So the four commands behind `tests/group/14_mod_sentence.ml` are exactly:

    python minilang.py ast   tests/group/14_mod_sentence.ml
    python minilang.py check tests/group/14_mod_sentence.ml
    python minilang.py run   tests/group/14_mod_sentence.ml --scope=static
    python minilang.py run   tests/group/14_mod_sentence.ml --scope=dynamic

`results.txt` records all 145 invocations in full — each program, the exact
command and its actual output — so it doubles as the complete command list for
the report's Appendix C.

Note that `run_tests.py` overwrites `results.txt`, so pass `--out` when running
only a subset.

## Notes on the language

- Integer division rounds **toward zero**, so `(0 - 7) / 2` is `-3`. Python's
  `//` rounds down, so `interpreter._idiv` does the rounding itself.
- `%` is the remainder of that division and takes the sign of the left
  operand, so `(0 - 7) % 2` is `-1`.
- Division by zero, modulo by zero and a negative exponent in `^` are
  run-time errors.
- `and` and `or` short-circuit, and `if` never evaluates the untaken branch.
- Functions take one int parameter and return an int, and are not recursive:
  the function name is not in scope inside its own body.
- Type checking is always lexical; `--scope` only affects evaluation.

## Test coverage by task

Programs are numbered in one sequence, not split by task, because most of them
carry evidence for several at once. Where a task needs its evidence pointed out:

| Task | Programs |
|---|---|
| 1 — Syntax | `13_pow_associativity.ml`, `14_mod_sentence.ml`, `18_max_sentence.ml` are the three test sentences; `01_precedence.ml` walks the whole precedence chain; `41_parse_error_let_operand.ml` and `42_parse_error_comparison_chain.ml` check the grammar is unambiguous; `43_mod_interleaved.ml` shows `%` interleaving with `*` and `/` |
| 2 — Lexer and parser | every program has an `ast` expectation; `11_parse_error_missing_then.ml`, `12_parse_error_unclosed.ml`, `41_parse_error_let_operand.ml`, `42_parse_error_comparison_chain.ml` and `public/05` are the parse errors |
| 3 — Static semantics | `24`–`40` are the seventeen dedicated programs, six well-typed and eleven that must be rejected; every one of the 48 programs is also run through `check`, since `run` type-checks before it evaluates |
| 4 — Dynamic semantics | `06_scope_offset.ml` and `07_scope_threshold.ml` differ between the scoping modes; `08`, `16` and `23` are the three run-time errors; `21` and `22` show short-circuit and lazy `if` |

The attribute grammar behind Task 3 is Appendix A of the report, and the
big-step rules behind Task 4 are Appendix B.
