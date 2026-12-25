# Appendix B — Big-step operational semantics

Task 4. Owner: Kasundi Bandaranayake.

## Judgement

`ρ ⊢ e ⇓ v` reads: in runtime environment `ρ`, expression `e` evaluates to value `v`.

Values are integers, `true`/`false`, and closures `⟨x, e_body, ρ_def⟩`, where
`ρ_def` is the environment stored at the definition. Under dynamic scoping no
environment is stored, written `⟨x, e_body, •⟩`.

## let

```
        ρ ⊢ e1 ⇓ v1        ρ ⊕ {x ↦ v1} ⊢ e2 ⇓ v2
        ───────────────────────────────────────────  (E-Let)
             ρ ⊢ let x = e1 in e2 ⇓ v2
```

`e1` is evaluated in `ρ`, *before* `x` is bound, so the bound name is not
visible in its own value.

## if

```
     ρ ⊢ e1 ⇓ true       ρ ⊢ e2 ⇓ v
     ──────────────────────────────────────  (E-IfTrue)
     ρ ⊢ if e1 then e2 else e3 ⇓ v


     ρ ⊢ e1 ⇓ false      ρ ⊢ e3 ⇓ v
     ──────────────────────────────────────  (E-IfFalse)
     ρ ⊢ if e1 then e2 else e3 ⇓ v
```

Only the taken branch appears in the premises, so the other branch is never
evaluated. This is why `if true then 1 else 2 / 0` is `1` and not an error.

## Function definition

The definition rule is where the two scoping modes diverge: static scoping
stores the current environment in the closure, dynamic scoping stores nothing.

```
     ρ ⊕ {f ↦ ⟨x, e1, ρ⟩} ⊢ e2 ⇓ v
     ────────────────────────────────────────────  (E-FunStatic)
     ρ ⊢ let fun f(x) = e1 in e2 ⇓ v


     ρ ⊕ {f ↦ ⟨x, e1, •⟩} ⊢ e2 ⇓ v
     ────────────────────────────────────────────  (E-FunDynamic)
     ρ ⊢ let fun f(x) = e1 in e2 ⇓ v
```

## Function application

```
   ρ(f) = ⟨x, e_b, ρ_def⟩     ρ ⊢ e ⇓ v     ρ_def ⊕ {x ↦ v} ⊢ e_b ⇓ v'
   ────────────────────────────────────────────────────────────────────  (E-AppStatic)
                          ρ ⊢ f(e) ⇓ v'


   ρ(f) = ⟨x, e_b, •⟩        ρ ⊢ e ⇓ v     ρ ⊕ {x ↦ v} ⊢ e_b ⇓ v'
   ────────────────────────────────────────────────────────────────────  (E-AppDynamic)
                          ρ ⊢ f(e) ⇓ v'
```

The two rules are identical except for the environment the body is evaluated
in: `ρ_def` (where the function was *defined*) against `ρ` (where it is
*called*). In `minilang_kit/interpreter.py` that is the single line

```python
outer = fn.env if scope == "static" else env
```

## Run-time error side conditions

```
   ρ ⊢ e1 ⇓ v1    ρ ⊢ e2 ⇓ v2    v2 ≠ 0            ρ ⊢ e1 ⇓ v1   ρ ⊢ e2 ⇓ v2   v2 ≥ 0
   ───────────────────────────────────────         ──────────────────────────────────
         ρ ⊢ e1 / e2 ⇓ v1 quot v2                        ρ ⊢ e1 ^ e2 ⇓ v1 ^ v2
```

`quot` rounds **toward zero**, and `v1 % v2` is `v1 - v2 * (v1 quot v2)`, so the
remainder takes the sign of `v1`: `(0 - 7) / 2 ⇓ -3` and `(0 - 7) % 2 ⇓ -1`.
When `v2 = 0` for `/` or `%`, or `v2 < 0` for `^`, no rule applies and
evaluation stops with `RUNTIME ERROR`.

`and` and `or` short-circuit, so the right operand has no premise when the left
one already decides the result:

```
     ρ ⊢ e1 ⇓ false                      ρ ⊢ e1 ⇓ true     ρ ⊢ e2 ⇓ v
     ───────────────────────            ──────────────────────────────
     ρ ⊢ e1 and e2 ⇓ false                   ρ ⊢ e1 and e2 ⇓ v
```

## Worked derivation: why `06_scope_offset.ml` differs

```
let base = 100 in
let fun shift(n) = n + base in
let base = 1 in
shift(5)
```

Write `ρ1 = {base ↦ 100}` and `ρ3` for the environment at the call, in which
`base` has been rebound to `1`.

**Static** — E-FunStatic stores `ρ1` in the closure, so E-AppStatic evaluates the
body in `ρ1 ⊕ {n ↦ 5}`, where `base` is still `100`:

```
ρ1 ⊕ {n ↦ 5} ⊢ n + base ⇓ 5 + 100 = 105
```

**Dynamic** — E-FunDynamic stores no environment, so E-AppDynamic evaluates the
body in `ρ3 ⊕ {n ↦ 5}`, and `ρ3` is the environment *at the call*, where the
third line has already rebound `base` to `1`:

```
ρ3 ⊕ {n ↦ 5} ⊢ n + base ⇓ 5 + 1 = 6
```

The function text is identical in both runs; only the environment chosen for
its body differs. `07_scope_threshold.ml` shows the same effect changing which
branch of an `if` is taken (`2` against `1`).

## Evidence

| Test | What it shows |
|---|---|
| `tests/mine/06_scope_offset.ml` | 105 static against 6 dynamic |
| `tests/mine/07_scope_threshold.ml` | 2 static against 1 dynamic |
| `tests/public/03_scoping.ml` | 7 static against 0 dynamic (the brief's example) |
| `tests/mine/08_runtime_div_zero.ml` | division by zero |
| `tests/mine/16_mod_by_zero.ml` | modulo by zero |
| `tests/mine/23_negative_exponent.ml` | negative exponent in `^` |
| `tests/mine/21_short_circuit.ml` | `and` does not evaluate its right operand |
| `tests/mine/22_lazy_if.ml` | the untaken branch of `if` is not evaluated |
