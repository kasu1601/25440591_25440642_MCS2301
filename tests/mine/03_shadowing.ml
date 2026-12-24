# An inner let shadows the outer binding of the same name
# expect ast: (let x 1 (let y (let x 10 (* x 2)) (+ x y)))
# expect check: OK
# expect static: 21
# expect dynamic: 21
let x = 1 in
let y = let x = 10 in x * 2 in
x + y
