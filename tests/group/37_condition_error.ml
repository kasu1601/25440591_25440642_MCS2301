# expect ast: (if 5 10 20)
# expect check: TYPE ERROR: if condition: expected bool, got int
if 5 then 10 else 20
