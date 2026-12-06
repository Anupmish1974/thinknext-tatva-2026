"""Accuracy benchmark for the offline checker (python benchmark.py).
Generates random linear equations ax + b = c (integer solution) with three kinds
of learner attempts: correct, sign error, arithmetic slip. Checks that the
checker flags exactly the right ones and identifies the right kind."""
import random
from checker import diagnose

random.seed(7)
N_LIN = N = 300
hits, kinds = 0, {"ok": [0, 0], "sign": [0, 0], "calc": [0, 0]}
for _ in range(N):
    a = random.choice([2, 3, 4, 5, 6, 7, 8, 9])
    x = random.randint(-9, 12)
    if x == 0:
        x = 4
    b = random.choice([-1, 1]) * random.randint(2, 20)
    c = a * x + b
    sb = f"+ {b}" if b > 0 else f"- {-b}"
    q = f"Solve for x: {a}x {sb} = {c}"
    t = random.choice(["ok", "sign", "calc"])
    if t == "ok":
        att = f"Step 1: {a}x = {c - b}\nStep 2: x = {x}"
    elif t == "sign":
        att = f"Step 1: {a}x = {c + b}\nStep 2: x = {(c + b) / a:g}"
    else:
        att = f"Step 1: {a}x = {c - b + random.choice([-3, -2, 2, 3])}\nStep 2: x = {x + 1}"
    r = diagnose(q, att)
    got = "ok" if r and r["ok"] else (r["kind"] if r else "none")
    kinds[t][1] += 1
    if got == t:
        hits += 1
        kinds[t][0] += 1
print(f"Linear equations: {hits}/{N} = {hits / N:.1%}")
for k, (h, n) in kinds.items():
    print(f"  {k:5s}: {h}/{n}")

# ---- averages and "p% of N" ----
M, hits2 = 300, 0
for _ in range(M):
    if random.random() < 0.5:
        nums = [random.randint(5, 40) for _ in range(random.randint(3, 6))]
        S, n = sum(nums), len(nums)
        q = "Find the average of " + ", ".join(map(str, nums))
        plus = "+".join(map(str, nums))
        t = random.choice(["ok", "avgcount", "avgsum"])
        if t == "ok":
            att = f"Step 1: {plus} = {S}\nStep 2: {S} / {n} = {S / n:g}"
        elif t == "avgcount":
            k = n + random.choice([-1, 1])
            att = f"Step 1: {plus} = {S}\nStep 2: {S} / {k} = {S / k:g}"
        else:
            att = f"Step 1: {plus} = {S + random.choice([-5, 3, 7])}\nStep 2: ..."
    else:
        p, base = random.choice([5, 10, 12, 15, 20, 25, 35]), random.choice([80, 120, 200, 240, 360, 500])
        q = f"What is {p}% of {base}?"
        t = random.choice(["ok", "pct"])
        E = p * base / 100
        att = (f"Step 1: {p}/100 = {p / 100:g}\nStep 2: {p / 100:g} * {base} = {E:g}" if t == "ok"
               else f"Step 1: {p} * {base} = {p * base}\nStep 2: {p * base} / 10 = {p * base / 10:g}")
    r = diagnose(q, att)
    got = "ok" if r and r["ok"] else (r["kind"] if r else "none")
    hits2 += got == t
print(f"Average / percent-of: {hits2}/{M} = {hits2 / M:.1%}")
print(f"TOTAL: {hits + hits2}/{N_LIN + M} = {(hits + hits2) / (N_LIN + M):.1%}")
