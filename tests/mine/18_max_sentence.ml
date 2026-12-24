# Construct sentence for max: call syntax, so it binds as a primary
# expect ast: (* (max (+ 1 2) 3) 2)
# expect check: OK
# expect static: 6
# expect dynamic: 6
max(1 + 2, 3) * 2
