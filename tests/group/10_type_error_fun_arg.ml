# A function takes an int, but is applied to a bool
# expect ast: (fun double n (* n 2) (call double (< 1 2)))
# expect check: TYPE ERROR: argument of function 'double': expected int, got bool
let fun double(n) = n * 2 in
double(1 < 2)
