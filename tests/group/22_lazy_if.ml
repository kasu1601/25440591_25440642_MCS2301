# the else branch is not evaluated, so its division by zero cannot happen
# expect ast: (if true 1 (/ 2 0))
# expect check: OK
# expect static: 1
# expect dynamic: 1
if true then 1 else 2 / 0
