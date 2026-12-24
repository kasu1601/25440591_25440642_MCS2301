"""Group variant, derived from the digits d1 and d2 in variant.txt.

d1 picks the associativity of '^' and extra construct A; d2 picks construct B.
If both digits give the same row, B is the next row down (wrapping).
"""
import os
from dataclasses import dataclass
from pathlib import Path

ROWS = ["neg", "mod", "max", "xor", "cmp"]

DIGIT_ROW = {0: "neg", 5: "neg",
             1: "mod", 6: "mod",
             2: "max", 7: "max",
             3: "xor", 8: "xor",
             4: "cmp", 9: "cmp"}

LABELS = {"neg": "unary minus -e",
          "mod": "modulo e1 % e2",
          "max": "built-in max(e1, e2)",
          "xor": "exclusive or e1 xor e2",
          "cmp": "comparisons <= and !="}


@dataclass(frozen=True)
class Variant:
    d1: int
    d2: int
    construct_a: str
    construct_b: str

    @property
    def pow_right(self) -> bool:
        return self.d1 % 2 == 0

    def has(self, name: str) -> bool:
        return name in (self.construct_a, self.construct_b)

    def describe(self) -> str:
        assoc = "right" if self.pow_right else "left"
        return (f"d1={self.d1}, d2={self.d2}; '^' is {assoc}-associative; "
                f"A: {LABELS[self.construct_a]}; B: {LABELS[self.construct_b]}")


def resolve(d1: int, d2: int) -> Variant:
    a = DIGIT_ROW[d1]
    b = DIGIT_ROW[d2]
    if a == b:
        b = ROWS[(ROWS.index(a) + 1) % len(ROWS)]
    return Variant(d1, d2, a, b)


def load(path: str | os.PathLike | None = None) -> Variant:
    override = os.environ.get("MINILANG_VARIANT", "").strip()
    if len(override) == 2 and override.isdigit():
        return resolve(int(override[0]), int(override[1]))
    p = Path(path) if path else Path(__file__).resolve().parent.parent / "variant.txt"
    if not p.exists():
        raise ValueError(f"{p} not found; it must hold d1 and d2, one digit per line")
    digits = [int(t) for t in p.read_text(encoding="utf-8").split()
              if len(t) == 1 and t.isdigit()]
    if len(digits) < 2:
        raise ValueError(f"{p} must hold d1 and d2, one digit per line")
    return resolve(digits[0], digits[1])


_cached: Variant | None = None


def current() -> Variant:
    global _cached
    if _cached is None:
        _cached = load()
    return _cached
