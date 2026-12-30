# Scoping test 1: shift sees base = 100 statically, base = 1 dynamically
# expect ast: (let base 100 (fun shift n (+ n base) (let base 1 (call shift 5))))
# expect check: OK
# expect static: 105
# expect dynamic: 6
let base = 100 in
let fun shift(n) = n + base in
let base = 1 in
shift(5)
