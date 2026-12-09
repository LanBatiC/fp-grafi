"""Exact induction checks for the two capped diamond-chain formulas in the report.

Run with: sage scripts/chains.sage
The second indeterminate z stands for 2^k, so the next block sends (k,z)
to (k+1,2*z). All identities below are checked in a polynomial ring over QQ.
"""
R.<k,z> = PolynomialRing(QQ, 2)

# A and B count geodesics to the free port and their total length.
# T is the total geodesic distance inside the open chain ED^k.
A = 12*z - 5
B = (36*k - 14)*z + 24
T = (180*k - 298)*z + 74*k + 319
assert (A(0,1), B(0,1), T(0,1)) == (7,10,21)
assert A(k+1,2*z) == 5 + 2*A
assert B(k+1,2*z) == 6 + 2*B + 6*A
assert T(k+1,2*z) == T + 9 + 5*B + 11*A

# Closing the chain by a second E adds its internal and cross-bridge pairs.
assert T + 21 + 7*B + 17*A == (432*k - 192)*z + 74*k + 423

# For the Wiener index a pair contributes its distance once.
size = 5 + 4*k
b = 6 + 13*k + 6*k^2
W = 13 + 33*k + 30*k^2 + 8*k^3
assert (b(0,1), W(0,1)) == (6,13)
assert b(k+1,2*z) == 4 + b + 3*size
assert W(k+1,2*z) == W + 7 + 4*b + 8*size
assert W + 13 + 5*b + 11*size == 8*k^3 + 60*k^2 + 142*k + 111
print("SageMath verified the initial values, bridge recurrences and closed forms for every k >= 0.")
