import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def brute_sigma(n):
    s = 0
    for d in range(1, isqrt(n) + 1):
        if n % d == 0:
            s += d
            if d * d != n:
                s += n // d
    return s


def make_runner(tmp, src_text):
    src = tmp / "main_test.py"
    src.write_text(src_text)
    return src


def run_case(src, vals, tag):
    inp = tmp_dir / "input"
    out = tmp_dir / "output"
    inp.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    (inp / f"{tag}.in").write_text(f"{len(vals)}\n" + "\n".join(map(str, vals)) + "\n")
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, str(src)], capture_output=True)
    dt = time.perf_counter() - t0
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode())
    got = [int(x) for x in (out / f"{tag}.out").read_text().split()]
    return got, dt


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7):
        if n == p:
            return True
        if n % p == 0:
            return False
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def next_prime(x):
    if x % 2 == 0:
        x += 1
    while not is_prime(x):
        x += 2
    return x


def rand_prime(lo, hi, rng):
    while True:
        n = rng.randrange(lo, hi) | 1
        if is_prime(n):
            return n


def main():
    global tmp_dir
    src_text = (HERE / "main.py").read_text()
    if "/input" not in src_text or "/output" not in src_text:
        raise SystemExit("main.py must contain /input and /output paths")
    tmp = Path(tempfile.mkdtemp(prefix="dsv_"))
    tmp_dir = tmp
    src = make_runner(tmp, src_text.replace("/input", str(tmp / "input")).replace("/output", str(tmp / "output")))
    ex = HERE / "examples"
    ex_in = ex / "input" if (ex / "input").is_dir() else ex
    ex_ref = ex / "reference" if (ex / "reference").is_dir() else ex
    examples = []
    if ex_in.is_dir():
        for p in sorted(ex_in.iterdir()):
            if p.suffix == ".in":
                ref = ex_ref / (p.stem + ".out")
                if ref.exists():
                    examples.append((p, ref))
    if examples:
        for p, ref in examples:
            inp = tmp / "input"
            out = tmp / "output"
            inp.mkdir(exist_ok=True)
            out.mkdir(exist_ok=True)
            for old in inp.iterdir():
                old.unlink()
            for old in out.iterdir():
                old.unlink()
            shutil.copy(p, inp / p.name)
            r = subprocess.run([sys.executable, str(src)], capture_output=True)
            if r.returncode != 0:
                raise SystemExit(f"example {p.name} failed: {r.stderr.decode()}")
            got = (out / (p.stem + ".out")).read_bytes()
            want = ref.read_bytes()
            if got != want:
                raise SystemExit(f"example {p.name} mismatch")
        print(f"examples OK: {len(examples)}")
    else:
        print("examples: none found")

    rng = random.Random(12345)
    cases = []
    want = []
    for _ in range(2000):
        n = rng.randint(2, 5000)
        cases.append(n)
        want.append(brute_sigma(n))
    for _ in range(200):
        p = rand_prime(2**29, 2**31 - 1, rng)
        q = rand_prime(2**29, 2**31 - 1, rng)
        n = p * q
        if n < 2**62:
            cases.append(n)
            want.append((p + 1) * (q + 1))
    for p in (2, 3, 5, 7, 101, 1009):
        for e in range(1, 12):
            n = p ** e
            if n < 2**62:
                cases.append(n)
                want.append((p ** (e + 1) - 1) // (p - 1))
    for _ in range(40):
        p = rand_prime(2**50, 2**62 - 1, rng)
        cases.append(p)
        want.append(p + 1)
    for base in (2**31 - 1, 2**30 - 35):
        p = next_prime(base)
        if p < 2**62:
            cases.append(p)
            want.append(p + 1)

    got, dt = run_case(src, cases, "random")
    if got != want:
        for i, (g, w) in enumerate(zip(got, want)):
            if g != w:
                raise SystemExit(f"mismatch at {i}: n={cases[i]} got {g} want {w}")
        raise SystemExit("length mismatch")
    print(f"cross-checks OK: {len(cases)} cases")

    for name in ("p1-practice", "p2-full"):
        ref = ex_in / f"{name}.in"
        if ref.exists():
            for old in (tmp / "input").iterdir():
                old.unlink()
            shutil.copy(ref, tmp / "input" / ref.name)
            times = []
            for _ in range(5):
                for old in (tmp / "output").iterdir():
                    old.unlink()
                t0 = time.perf_counter()
                r = subprocess.run([sys.executable, str(src)], capture_output=True)
                times.append(time.perf_counter() - t0)
                if r.returncode != 0:
                    raise SystemExit(r.stderr.decode())
            print(f"timing {name}: best {min(times):.4f}s all " + " ".join(f"{t:.4f}" for t in times))
        else:
            print(f"timing {name}: missing")
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
