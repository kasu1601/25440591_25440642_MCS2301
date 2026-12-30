# Modulo by zero is a run-time error
# expect ast: (let d 3 (% 7 (- d 3)))
# expect check: OK
# expect static: RUNTIME ERROR: modulo by zero
# expect dynamic: RUNTIME ERROR: modulo by zero
let d = 3 in
7 % (d - 3)
