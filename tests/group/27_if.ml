# expect ast: (if (< 3 5) 10 20)
# expect check: OK
# expect static: 10
# expect dynamic: 10
if 3 < 5 then 10 else 20
