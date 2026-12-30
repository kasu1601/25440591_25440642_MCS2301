# % needs two int operands
# expect ast: (% true 2)
# expect check: TYPE ERROR: left operand of '%': expected int, got bool
true % 2
