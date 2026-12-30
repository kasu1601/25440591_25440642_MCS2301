# Function definition and application; the body uses an outer binding
# expect ast: (let step 4 (fun bump n (+ (* n step) 1) (+ (call bump 3) (call bump 0))))
# expect check: OK
# expect static: 14
# expect dynamic: 14
let step = 4 in
let fun bump(n) = n * step + 1 in
bump(3) + bump(0)
