# Type-correct, but '^' is given a negative exponent at run time
# expect ast: (let e (- 0 1) (^ 2 e))
# expect check: OK
# expect static: RUNTIME ERROR: negative exponent
# expect dynamic: RUNTIME ERROR: negative exponent
let e = 0 - 1 in
2 ^ e
