# expect ast: (if true 10 false)
# expect check: TYPE ERROR: if branches must have the same type: got int and bool
if true then 10 else false
