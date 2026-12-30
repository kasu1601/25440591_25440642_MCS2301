# The bracket opened before 2 is never closed
# expect ast: PARSE ERROR at 3:16: expected )
let x = (2 + 3 in
x + 1
