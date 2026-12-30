# expect ast: (fun square x (* x x) (call square true))
# expect check: TYPE ERROR: argument of function 'square': expected int, got bool
let fun square(x) = x * x in square(true)
