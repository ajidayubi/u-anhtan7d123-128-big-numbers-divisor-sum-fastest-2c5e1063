"""Sum of all positive divisors for up to 128 integers below 2^62.

Reads /input/<id>.in and writes /output/<id>.out (stdin/stdout when no
/input case exists, for local testing). Each number is factored by trial
division with the primes below 1000, a deterministic Miller-Rabin test
for 64-bit integers, and Pollard's rho in Brent's form with batched
gcds; sigma is the product of (p**(e+1) - 1) // (p - 1) over the
prime powers, in exact Python integers.
"""

import os
import sys
from glob import glob
from math import gcd, isqrt


def small_primes(limit=1000):
    sieve = bytearray(b"\x01") * limit
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i :: i] = b"\x00" * len(sieve[i * i :: i])
    return [i for i, ok in enumerate(sieve) if ok]


PRIMES = small_primes()
# Bases that decide primality for every integer below 2**64.
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard_brent(n):
    """One nontrivial factor of composite n; restarts with new constants."""
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(128, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def factor_into(n, counts):
    """Add the prime factorization of n into the counts dict."""
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            counts[m] = counts.get(m, 0) + 1
            continue
        root = isqrt(m)
        if root * root == m:
            sub = {}
            factor_into(root, sub)
            for p, e in sub.items():
                counts[p] = counts.get(p, 0) + 2 * e
            continue
        d = pollard_brent(m)
        stack.append(d)
        stack.append(m // d)


def sigma(n, cache):
    if n in cache:
        return cache[n]
    counts = {}
    m = n
    for p in PRIMES:
        if p * p > m:
            break
        while m % p == 0:
            counts[p] = counts.get(p, 0) + 1
            m //= p
        if m == 1:
            break
    if m > 1:
        factor_into(m, counts)
    total = 1
    for p, e in counts.items():
        total *= (pow(p, e + 1) - 1) // (p - 1)
    cache[n] = total
    return total


def solve(text):
    values = [int(tok) for tok in text.split()]
    if not values:
        return ""
    count = values[0]
    cache = {}
    return "".join(
        "%d\n" % sigma(x, cache) for x in values[1 : 1 + count]
    )


def main():
    cases = sorted(glob("/input/*.in"))
    if cases:
        with open(cases[0], "r", encoding="utf-8") as fh:
            answer = solve(fh.read())
        name = os.path.basename(cases[0])[:-3] + ".out"
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name), "w", encoding="utf-8") as fh:
            fh.write(answer)
    else:
        sys.stdout.write(solve(sys.stdin.read()))


if __name__ == "__main__":
    main()
