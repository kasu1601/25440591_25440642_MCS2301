# Type-correct, but divides by zero at run time
# expect ast: (let n 3 (/ 100 (- n 3)))
# expect check: OK
# expect static: RUNTIME ERROR: division by zero
# expect dynamic: RUNTIME ERROR: division by zero
let n = 3 in
100 / (n - 3)
