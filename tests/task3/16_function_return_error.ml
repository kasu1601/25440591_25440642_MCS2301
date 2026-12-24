# expect ast: (fun f x true (call f 5))
# expect check: TYPE ERROR: return type of function 'f': expected int, got bool
let fun f(x) = true in f(5)
