# Core precedence: ^ before * /, * / before + -, left associativity
# expect ast: (- (+ 1 (* 2 (^ 3 2))) (/ 20 3))
# expect check: OK
# expect static: 13
# expect dynamic: 13
1 + 2 * 3 ^ 2 - 20 / 3
