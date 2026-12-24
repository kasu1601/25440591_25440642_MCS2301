

\# Appendix A - MiniLang Attribute Grammar



\## Group Information



\- Index numbers: 25440591 and 25440642

\- Variant: d1 = 1, d2 = 2

\- Construct A: Modulo

\- Construct B: Maximum

\- Exponentiation: Left-associative



\## Attribute Definitions



Each expression E has two attributes:



1\. E.env: Inherited type environment.

2\. E.type: Synthesized expression type.



The supported expression types are int and bool.

Function declarations are represented by int->int.



Notation:



\- Gamma denotes the current type environment.

\- Gamma\[x:t] denotes a copy of Gamma extended

&#x20; with identifier x of type t.

\- error denotes a static type error.

\- Function names must be called and cannot be

&#x20; used as ordinary expression values.



\## Attribute Grammar Table



| Production | Semantic rules |

|---|---|

| Program -> Expr | Expr.env = empty environment; Program.type = Expr.type. |

| Primary -> Integer | Primary.type = int. |

| Primary -> Boolean | Primary.type = bool. |

| Primary -> Identifier | Look up Identifier in Gamma. If absent or bound to a function, report error. Otherwise return its declared type. |

| AddExpr -> E1 + E2 | E1.env = E2.env = Gamma. Require E1.type = E2.type = int. Result type = int. |

| AddExpr -> E1 - E2 | E1.env = E2.env = Gamma. Require both operand types to be int. Result type = int. |

| MulExpr -> E1 \* E2 | E1.env = E2.env = Gamma. Require both operand types to be int. Result type = int. |

| MulExpr -> E1 / E2 | E1.env = E2.env = Gamma. Require both operand types to be int. Result type = int. |

| MulExpr -> E1 % E2 | E1.env = E2.env = Gamma. Require both operand types to be int. Result type = int. |

| PowerExpr -> E1 ^ E2 | E1.env = E2.env = Gamma. Require both operand types to be int. Result type = int. |

| CompareExpr -> E1 < E2 | E1.env = E2.env = Gamma. Require both operand types to be int. Result type = bool. |

| CompareExpr -> E1 == E2 | E1.env = E2.env = Gamma. Require both operand types to be int. Result type = bool. |

| AndExpr -> E1 and E2 | E1.env = E2.env = Gamma. Require both operand types to be bool. Result type = bool. |

| OrExpr -> E1 or E2 | E1.env = E2.env = Gamma. Require both operand types to be bool. Result type = bool. |

| NotExpr -> not E | E.env = Gamma. Require E.type = bool. Result type = bool. |

| Primary -> (E) | E.env = Gamma. Primary.type = E.type. |

| MaxExpr -> max(E1,E2) | E1.env = E2.env = Gamma. Require both operand types to be int. Result type = int. |

| LetExpr -> let x = E1 in E2 | E1.env = Gamma. E2.env = Gamma\[x:E1.type]. LetExpr.type = E2.type. |

| IfExpr -> if C then E1 else E2 | C.env = E1.env = E2.env = Gamma. Require C.type = bool and E1.type = E2.type. IfExpr.type = E1.type. |

| FunExpr -> let fun f(x) = E1 in E2 | E1.env = Gamma\[x:int]. Require E1.type = int. E2.env = Gamma\[f:int->int]. FunExpr.type = E2.type. |

| CallExpr -> f(E) | E.env = Gamma. Require Gamma\[f] = int->int and E.type = int. CallExpr.type = int. |

| Pass-through production P -> C | C.env = P.env. P.type = C.type. |



Any violation of a required type produces a TYPE ERROR.



\## Implementation Mapping



The inherited environment is represented by a Python

dictionary passed to check(node, env).



The synthesized type is the value returned by check().



The environment is copied when entering a let binding

or function definition. This preserves lexical scope

and allows variable shadowing.



The type checker traverses both operands of binary

expressions and both branches of conditional expressions.



Modulo and max require two integer operands and

produce an integer result.



Functions are non-recursive and have the fixed

signature int->int.



Runtime errors such as division by zero are not

static type errors. They are handled by the interpreter.



