# expect ast: (let x 5 (let x true x))
# expect check: OK
# expect static: true
# expect dynamic: true
let x = 5 in let x = true in x
