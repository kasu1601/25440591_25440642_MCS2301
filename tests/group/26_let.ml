# expect ast: (let x 10 (+ x 5))
# expect check: OK
# expect static: 15
# expect dynamic: 15
let x = 10 in x + 5
