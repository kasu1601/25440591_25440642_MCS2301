# not binds tighter than and, and binds tighter than or
# expect ast: (let x 7 (or (== x 7) (and (not (< x 3)) (== x 0))))
# expect check: OK
# expect static: true
# expect dynamic: true
let x = 7 in
x == 7 or not (x < 3) and x == 0
