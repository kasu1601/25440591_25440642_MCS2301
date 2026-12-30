# and stops at a false left operand, so the division by zero is never reached
# expect ast: (and false (== (/ 1 0) 0))
# expect check: OK
# expect static: false
# expect dynamic: false
false and 1 / 0 == 0
