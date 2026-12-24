# expect ast: (fun square x (* x x) (call square 5))
# expect check: OK
# expect static: 25
# expect dynamic: 25
let fun square(x) = x * x in square(5)
