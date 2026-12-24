# The remainder takes the sign of the left operand: (0 - 7) % 2 is -1
# expect ast: (let a (- 0 7) (% a 2))
# expect check: OK
# expect static: -1
# expect dynamic: -1
let a = 0 - 7 in
a % 2
