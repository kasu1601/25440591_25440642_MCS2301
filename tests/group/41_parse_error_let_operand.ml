# Task 1 unambiguity: a let is not an operand, so this has one reading, not two
# expect ast: PARSE ERROR at 3:5: expected an expression
1 - let x = 2 in x - 100
