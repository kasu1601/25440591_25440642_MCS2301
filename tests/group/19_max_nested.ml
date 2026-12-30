# max nested inside max
# expect ast: (let a 9 (max (max 1 a) 4))
# expect check: OK
# expect static: 9
# expect dynamic: 9
let a = 9 in
max(max(1, a), 4)
