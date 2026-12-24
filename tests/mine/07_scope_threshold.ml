# Scoping test 2: rebinding limit changes which branch ok takes
# expect ast: (let limit 10 (fun ok n (if (< n limit) 1 0) (let limit 3 (+ (call ok 5) (call ok 2)))))
# expect check: OK
# expect static: 2
# expect dynamic: 1
let limit = 10 in
let fun ok(n) = if n < limit then 1 else 0 in
let limit = 3 in
ok(5) + ok(2)
