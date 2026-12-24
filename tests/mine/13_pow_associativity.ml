# Task 1 sentence: with d1 = 1, ^ is left-associative
# expect ast: (- (- (^ (^ 2 3) 2) 4) (* 1 1))
# expect check: OK
# expect static: 59
# expect dynamic: 59
2 ^ 3 ^ 2 - 4 - 1 * 1
