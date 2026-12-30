# max needs two int operands
# expect ast: (max true 1)
# expect check: TYPE ERROR: first argument of max: expected int, got bool
max(true, 1)
