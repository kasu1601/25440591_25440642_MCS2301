# expect ast: (fun f x (call f x) (call f 5))
# expect check: TYPE ERROR: undeclared function 'f'
let fun f(x) = f(x) in f(5)
