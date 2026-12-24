
# MiniLang Task 1 arithmetic verification

d1 = 1
d2 = 2

print("Group variant")
print("d1 =", d1)
print("d2 =", d2)

print("Exponentiation: Left-associative")
print("Construct A: Modulo")
print("Construct B: Max")

# Test sentence 1
result1 = ((2 ** 3) ** 2) - 4 - (1 * d1)

# Test sentence 2
result2 = ((7 % 3) * 2) + 1

# Test sentence 3
result3 = max(1 + 2, 3) * 2

print("\nTest 1:", result1)
print("Test 2:", result2)
print("Test 3:", result3)

assert result1 == 59
assert result2 == 3
assert result3 == 6

print("\nAll arithmetic checks passed.")
