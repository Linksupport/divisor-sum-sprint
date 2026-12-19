from os import listdir
from math import gcd, isqrt


def _make_primes(limit):
    s = bytearray(b"\x01") * (limit + 1)
    s[0] = s[1] = 0
    for i in range(2, isqrt(limit) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, limit + 1, i)))
    return [i for i in range(2, limit + 1) if s[i]]


PRIMES = _make_primes(1000)
PRIMORIAL = 1
for _p in PRIMES:
    PRIMORIAL *= _p

_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
_BATCH = 256


def _is_prime(n, _pow=pow, _bases=_BASES, _bit_length=int.bit_length):
    m = n - 1
    s = _bit_length(m & -m) - 1
    d = m >> s
    for a in _bases:
        a %= n
        if not a:
            continue
        x = _pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n, _gcd=gcd, B=_BATCH):
    c = 0
    while True:
        c += 1
        y = c + 3
        r = 1
        g = 1
        x = 0
        ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                q = 1
                lim = r - k
                if lim > B:
                    lim = B
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = _gcd(q, n)
                k += B
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = _gcd(x - ys, n)
            if g == n:
                if c > 64:
                    c = 0
                continue
        return g


def _factor(x, fac, _isqrt=isqrt):
    stack = [(x, 1)]
    while stack:
        v, mult = stack.pop()
        r = _isqrt(v)
        if r * r == v:
            stack.append((r, mult << 1))
            continue
        if _is_prime(v):
            fac[v] = fac.get(v, 0) + mult
            continue
        d = _rho(v)
        stack.append((d, mult))
        stack.append((v // d, mult))


def _sigma(x):
    fac = {}
    g = gcd(x, PRIMORIAL)
    if g != 1:
        for p in PRIMES:
            if g % p == 0:
                e = 0
                while x % p == 0:
                    x //= p
                    e += 1
                fac[p] = e
                g //= p
                if g == 1:
                    break
    if x > 1:
        _factor(x, fac)
    res = 1
    for p, e in fac.items():
        if e == 1:
            res *= p + 1
        else:
            res *= (p ** (e + 1) - 1) // (p - 1)
    return res


def _main():
    name = None
    for f in listdir("/input"):
        if f.endswith(".in"):
            name = f
            break
    with open("/input/" + name, "rb") as fh:
        data = fh.read().split()
    n = int(data[0])
    cache = {}
    out = []
    for tok in data[1:n + 1]:
        x = int(tok)
        r = cache.get(x)
        if r is None:
            r = _sigma(x)
            cache[x] = r
        out.append(str(r))
    with open("/output/" + name[:-3] + ".out", "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    _main()
