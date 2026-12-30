# Construct A sits inside MulExpr, so % interleaves with * and / at one level
# expect ast: (* (% (/ 100 7) 4) 2)
# expect check: OK
# expect static: 4
# expect dynamic: 4
100 / 7 % 4 * 2
