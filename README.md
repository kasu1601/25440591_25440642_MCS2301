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
| `tests/mine/` | Our 23 test programs | 2, 4 |
| `tests/task3/` | The 20 static-semantics test programs | 3 |
| `results.txt` | Actual output of every test, as in Appendix C | — |
| `docs/appendix_a_attribute_grammar.md` | Appendix A: attribute grammar | 3 |
| `docs/appendix_b_operational_semantics.md` | Appendix B: big-step rules | 4 |

Build step: none, this is a Python submission.

## Commands

    python minilang.py ast FILE                  # AST as one S-expression
    python minilang.py check FILE                # OK, or the type error
    python minilang.py run FILE --scope=static   # result under static scoping
    python minilang.py run FILE --scope=dynamic  # result under dynamic scoping

On a system where `python` is not aliased to Python 3, use `python3` instead;
`results.txt` was generated with `python3`.

For example, the scoping difference required by Task 4:

    python minilang.py run tests/mine/06_scope_offset.ml --scope=static    # 105
    python minilang.py run tests/mine/06_scope_offset.ml --scope=dynamic   # 6

## Running the tests

    python run_tests.py                  # every .ml file under tests/, writes results.txt
    python run_tests.py tests/public     # the public tests only

All 48 programs pass, for 151 expectations in total: 78 from the 23 programs
in `tests/mine/` (Tasks 2 and 4), 58 from the 20 in `tests/task3/` (Task 3) and
15 from the 5 public tests.

Each program states its expected output in `# expect` lines, one per command
that applies to it:

| Programs | Commands that apply |
|---|---|
| `mine/01`–`08`, `13`–`16`, `18`–`19`, `21`–`23`, `public/01`–`03` | `ast`, `check`, `static`, `dynamic` |
| `mine/09`, `10`, `17`, `20`, `public/04` | `ast`, `check` |
| `mine/11`, `12`, `public/05` | `ast` |

So the four commands behind `tests/mine/14_mod_sentence.ml` are exactly:

    python minilang.py ast   tests/mine/14_mod_sentence.ml
    python minilang.py check tests/mine/14_mod_sentence.ml
    python minilang.py run   tests/mine/14_mod_sentence.ml --scope=static
    python minilang.py run   tests/mine/14_mod_sentence.ml --scope=dynamic

`results.txt` records all 151 invocations in full — each program, the exact
command and its actual output — so it doubles as the complete command list for
Appendix C.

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

## Task 3 - Static Semantics and Type Checking

### Group Variant

- Index numbers: 25440591 and 25440642
- d1 = 1
- d2 = 2
- Exponentiation: Left-associative
- Construct A: Modulo (%)
- Construct B: Maximum (max)

### Implementation

The static type checker is implemented in `minilang_kit/typechecker.py`.

It uses inherited type environments and synthesized expression types to validate MiniLang programs before execution.

Supported features:

- Integer and boolean literals
- Arithmetic and comparison operators
- Boolean operators
- Variable declarations and lexical scope
- Variable shadowing
- Conditional expressions
- Function definitions and applications
- Modulo and maximum operations
- Static type error detection

### Attribute Grammar

The attribute grammar is documented in:

`docs/appendix_a_attribute_grammar.md`

### Running the Type Checker

    python minilang.py check tests/public/01_arithmetic.ml

### Running Task 3 Tests

    python run_tests.py tests/task3 --out task3_results.txt   # this folder only

### Test Results

- Total test programs: 20
- Positive test programs: 9
- Negative test programs: 11
- Passed tests: 20

These 20 are included in the repository-wide `results.txt`, which `run_tests.py`
regenerates over every folder under `tests/`. Pass `--out` as above if you want
a separate file for this folder, since the default overwrites `results.txt`.
