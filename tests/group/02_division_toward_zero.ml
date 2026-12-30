# Integer division rounds toward zero: (0 - 7) / 2 is -3, not -4
# expect ast: (let a (- 0 7) (let b (/ a 2) (* b 10)))
# expect check: OK
# expect static: -30
# expect dynamic: -30
let a = 0 - 7 in
let b = a / 2 in
b * 10
