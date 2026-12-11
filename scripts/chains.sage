"""Z indukcijo preveri obe formuli iz poročila za verige diamantov s kapicama.

Program zaženemo z ukazom sage scripts/chains.sage.
Spremenljivka z predstavlja 2^k, zato ob dodajanju bloka par (k,z)
preide v (k+1,2*z). Vse identitete preverimo v polinomskem kolobarju nad QQ.
"""
R.<k,z> = PolynomialRing(QQ, 2)

# A je število geodetk do prostega priključka, B pa njihova skupna dolžina.
# T je skupna geodetska razdalja v odprti verigi ED^k.
A = 12*z - 5
B = (36*k - 14)*z + 24
T = (180*k - 298)*z + 74*k + 319
assert (A(0,1), B(0,1), T(0,1)) == (7,10,21)
assert A(k+1,2*z) == 5 + 2*A
assert B(k+1,2*z) == 6 + 2*B + 6*A
assert T(k+1,2*z) == T + 9 + 5*B + 11*A

# Ko verigo zaključimo z drugo kapico E, prištejemo prispevke parov vozlišč
# znotraj kapice in parov, ki jih povezujejo poti čez novi most.
assert T + 21 + 7*B + 17*A == (432*k - 192)*z + 74*k + 423

# Pri Wienerjevem indeksu razdaljo med vsakim parom vozlišč prištejemo enkrat.
size = 5 + 4*k
b = 6 + 13*k + 6*k^2
W = 13 + 33*k + 30*k^2 + 8*k^3
assert (b(0,1), W(0,1)) == (6,13)
assert b(k+1,2*z) == 4 + b + 3*size
assert W(k+1,2*z) == W + 7 + 4*b + 8*size
assert W + 13 + 5*b + 11*size == 8*k^3 + 60*k^2 + 142*k + 111
print("SageMath je potrdil začetne vrednosti, rekurzije za dodajanje mostov in obe formuli za vsak k >= 0.")
