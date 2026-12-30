# Uses a variable that was never bound
# expect ast: (let a 2 (+ a total))
# expect check: TYPE ERROR: undeclared variable 'total'
let a = 2 in
a + total
