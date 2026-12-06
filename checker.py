"""Offline (no API key) step checker for ThinkNext.

Real rule-based checks for five problem types so the app gives a genuine,
input-specific analysis even without a Gemini key. Returns None when the
problem type is not supported (the app then explains this honestly).
"""
import re

NUM = r"-?\d+(?:\.\d+)?"


def _f(s):
    s = s.replace(" ", "")
    if s in ("", "+"):
        return 1.0
    if s == "-":
        return -1.0
    return float(s)


def _fmt(v):
    return str(int(v)) if float(v).is_integer() else f"{v:.2f}".rstrip("0").rstrip(".")


# ---------- 1. Linear equation:  a x (+|-) b = c ----------
def _linear(question, attempt):
    m = re.search(r"(-?\d*\.?\d*)\s*x\s*([+-])\s*(\d+\.?\d*)\s*=\s*(-?\d+\.?\d*)", question)
    if not m:
        return None
    a = _f(m.group(1))
    b = float(m.group(3)) * (1 if m.group(2) == "+" else -1)
    c = float(m.group(4))
    if a == 0:
        return None
    x_true = (c - b) / a
    steps = [s.strip() for s in attempt.splitlines() if s.strip()]
    right, bad = [], None
    for i, s in enumerate(steps, 1):
        m2 = re.search(r"(-?\d*\.?\d*)\s*x\s*=\s*(-?\d+\.?\d*)\s*$", s)
        if not m2:
            continue
        k, v = _f(m2.group(1)), float(m2.group(2))
        if abs(k * x_true - v) < 1e-9:
            right.append(i)
        else:
            bad = (i, k, v)
            break
    if bad is None:
        if right:
            return dict(ok=True, right=right, step=None, kind="ok", answer=_fmt(x_true))
        return None
    i, k, v = bad
    # classic error: constant moved across '=' with the wrong sign
    sign_err = abs(v - k * ((c + b) / a)) < 1e-9
    return dict(ok=False, right=right, step=i, kind="sign" if sign_err else "calc",
                answer=_fmt(x_true), fix=f"{_fmt(a)}x = {_fmt(c - b)}")


# ---------- 2. Percentage growth ----------
def _growth(question, attempt):
    q = question.replace(",", "")
    m = re.search(r"from\D{0,6}(\d+(?:\.\d+)?).{0,40}?to\D{0,6}(\d+(?:\.\d+)?)", q, re.S | re.I)
    if not m or "percent" not in q.lower():
        return None
    old, new = float(m.group(1)), float(m.group(2))
    a = attempt.replace(",", "")
    dens = [float(x) for x in re.findall(r"/\s*\(?\s*(\d+(?:\.\d+)?)", a)]
    if not dens:
        return None
    ans = (new - old) / old * 100
    if any(abs(d - new) < 1e-9 for d in dens) and old != new:
        return dict(ok=False, right=[1], step=2, kind="base", answer=_fmt(ans) + "%")
    if any(abs(d - old) < 1e-9 for d in dens):
        return dict(ok=True, right=[1, 2], step=None, kind="ok", answer=_fmt(ans) + "%")
    return None


# ---------- 3. Python: dedupe keeping order ----------
def _dedupe(question, attempt):
    ql, al = question.lower(), attempt.lower()
    if "duplicate" not in ql or "order" not in ql:
        return None
    if re.search(r"list\(\s*set\(|set\(\s*\w+\s*\)", al) and "seen" not in al and "dict.fromkeys" not in al:
        return dict(ok=False, right=[], step=1, kind="set", answer="")
    if "seen" in al or "dict.fromkeys" in al:
        return dict(ok=True, right=[1], step=None, kind="ok", answer="")
    return None


# ---------- 4. Average / mean of a list ----------
def _average(question, attempt):
    m = re.search(r"(?:average|mean)\s+of\s+([^?]*)", question, re.I)
    if not m:
        return None
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", m.group(1).replace(",", " "))]
    if len(nums) < 2:
        return None
    S, n = sum(nums), len(nums)
    steps = [s.strip() for s in attempt.splitlines() if s.strip()]
    right = []
    for i, s in enumerate(steps, 1):
        if "+" in s and "=" in s:
            rhs = re.findall(NUM, s.split("=")[-1].replace(",", ""))
            if rhs and abs(float(rhs[-1]) - S) > 1e-9:
                return dict(ok=False, right=right, step=i, kind="avgsum", answer=_fmt(S / n))
            right.append(i)
            continue
        d = re.search(r"[/\u00f7]\s*\(?\s*(\d+(?:\.\d+)?)", s)
        if d:
            if abs(float(d.group(1)) - n) > 1e-9:
                return dict(ok=False, right=right, step=i, kind="avgcount", answer=_fmt(S / n), n=n)
            right.append(i)
    if right:
        return dict(ok=True, right=right, step=None, kind="ok", answer=_fmt(S / n))
    return None


# ---------- 5. Percent of a number ----------
def _percent_of(question, attempt):
    m = re.search(r"(\d+(?:\.\d+)?)\s*%\s*of\s*(\d+(?:\.\d+)?)", question.replace(",", ""), re.I)
    if not m:
        return None
    p, N = float(m.group(1)), float(m.group(2))
    E = p * N / 100
    okvals = [E, p / 100, N * p, N / 100, p * N]
    steps = [s.strip() for s in attempt.splitlines() if s.strip()]
    right = []
    for i, s in enumerate(steps, 1):
        if "=" not in s:
            continue
        rhs = re.findall(NUM, s.split("=")[-1].replace(",", ""))
        if not rhs:
            continue
        v = float(rhs[-1])
        if any(abs(v - o) < 1e-6 for o in okvals):
            right.append(i)
        else:
            return dict(ok=False, right=right, step=i, kind="pct", answer=_fmt(E))
    if right:
        return dict(ok=True, right=right, step=None, kind="ok", answer=_fmt(E))
    return None


MSG = {
    "en": {
        "right": "✅ **What You Did Right**",
        "gap": "⚠️ **Where the Mistake / Gap Is**",
        "hint": "💡 **ThinkNext Hint (Your Next Step)**",
        "recap": "📘 **Core Concept Recap**",
        "ok_right": "Every step you wrote checks out (steps: {s}).",
        "ok_gap": "No mistake found — your reasoning is consistent.",
        "ok_hint": "Substitute your result back into the original problem to confirm it.",
        "ok_recap": "Verifying by substitution is the fastest way to self-check.",
        "some_right": "Step(s) {s} are correct.",
        "none_right": "You picked a sensible starting approach.",
        "sign_gap": "Step {i} has a **sign error**: when a number crosses the `=` sign it must do the *opposite* operation.",
        "sign_hint": "Look at the constant next to x. If it is added on the left, what operation removes it from the left side? Redo Step {i} with that operation.",
        "sign_fix": "Correct step: `{fix}`. Final answer: **x = {ans}**.",
        "sign_recap": "To isolate x, undo each operation with its inverse (+ becomes −, × becomes ÷).",
        "calc_gap": "Step {i} does not stay equal to the original equation — check the arithmetic there.",
        "calc_hint": "Plug your Step {i} value back into the original equation. Do both sides still match?",
        "calc_fix": "Correct step: `{fix}`. Final answer: **x = {ans}**.",
        "calc_recap": "Each line must be equivalent to the line before it.",
        "base_gap": "Step {i} divides by the **new** value. Percentage growth is measured against the **starting** value.",
        "base_hint": "Which quarter is the baseline, Q1 or Q2? Redo the division with that number as the denominator.",
        "base_fix": "Correct answer: **{ans}**.",
        "base_recap": "Growth % = (new − old) ÷ old × 100.",
        "set_gap": "Step 1 uses `set()`, but a set does **not guarantee the original order**, so the requirement is broken.",
        "set_hint": "Keep a separate `seen` collection and build a new list while looping — add an item only if it is not in `seen` yet.",
        "set_fix": "Approach: loop over nums, check `seen`, append to result, then add to `seen`.",
        "set_recap": "Sets remove duplicates but are unordered; track seen items while iterating to keep order.",
        "avgsum_gap": "Step {i}: the sum you wrote does not match the numbers being added — re-add them carefully.",
        "avgsum_hint": "Add the numbers again in pairs, or from the other end, and compare with your total.",
        "avgsum_fix": "Correct approach: sum all values, then divide by how many there are. Answer: **{ans}**.",
        "avgsum_recap": "Average = (sum of all values) ÷ (how many values).",
        "avgcount_gap": "Step {i} divides by the wrong count. You must divide by the **number of values**, not any other number.",
        "avgcount_hint": "Count how many numbers the question lists. Use exactly that count as the divisor.",
        "avgcount_fix": "Correct answer: **{ans}**.",
        "avgcount_recap": "Average = (sum of all values) ÷ (how many values).",
        "pct_gap": "Step {i} gives a value that does not follow from the percentage rule.",
        "pct_hint": "\"Percent\" means \"per hundred\". First turn the percentage into a decimal or divide by 100, then apply it to the number.",
        "pct_fix": "Correct answer: **{ans}**.",
        "pct_recap": "p% of N = p ÷ 100 × N.",
        "unsupported": "Offline mode only checks: linear equations (ax + b = c), percentage growth, order-preserving de-duplication, averages and \"p% of N\". Add a free Gemini API key in the sidebar for full AI analysis of any problem.",
    },
    "hi": {
        "right": "✅ **आपने क्या सही किया**",
        "gap": "⚠️ **गलती / कमी कहाँ है**",
        "hint": "💡 **ThinkNext Hint (अगला कदम)**",
        "recap": "📘 **मूल अवधारणा**",
        "ok_right": "आपके सभी स्टेप सही हैं (स्टेप: {s})।",
        "ok_gap": "कोई गलती नहीं मिली — आपका तर्क सही है।",
        "ok_hint": "अपने उत्तर को मूल प्रश्न में रखकर जाँच लें।",
        "ok_recap": "उत्तर वापस रखकर जाँचना सबसे तेज़ तरीका है।",
        "some_right": "स्टेप {s} सही हैं।",
        "none_right": "आपने शुरुआत का तरीका सही चुना।",
        "sign_gap": "स्टेप {i} में **चिह्न (sign) की गलती** है: जब कोई संख्या `=` के पार जाती है तो उसकी *उल्टी* क्रिया होती है।",
        "sign_hint": "x के पास वाली संख्या देखें। अगर वह बाईं ओर जुड़ी है, तो उसे हटाने के लिए कौन सी क्रिया करनी होगी? स्टेप {i} दोबारा करें।",
        "sign_fix": "सही स्टेप: `{fix}`। अंतिम उत्तर: **x = {ans}**।",
        "sign_recap": "x अकेला करने के लिए हर क्रिया की उल्टी क्रिया करें (+ ↔ −, × ↔ ÷)।",
        "calc_gap": "स्टेप {i} मूल समीकरण के बराबर नहीं रहा — वहाँ गणना जाँचें।",
        "calc_hint": "स्टेप {i} का मान मूल समीकरण में रखकर देखें, क्या दोनों पक्ष बराबर हैं?",
        "calc_fix": "सही स्टेप: `{fix}`। अंतिम उत्तर: **x = {ans}**।",
        "calc_recap": "हर पंक्ति पिछली पंक्ति के बराबर होनी चाहिए।",
        "base_gap": "स्टेप {i} में **नए** मान से भाग दिया गया है। प्रतिशत वृद्धि **शुरुआती** मान के आधार पर निकलती है।",
        "base_hint": "आधार (baseline) कौन सी तिमाही है, Q1 या Q2? उसी संख्या से भाग देकर दोबारा करें।",
        "base_fix": "सही उत्तर: **{ans}**।",
        "base_recap": "वृद्धि % = (नया − पुराना) ÷ पुराना × 100।",
        "set_gap": "स्टेप 1 में `set()` है, पर set **मूल क्रम की गारंटी नहीं देता**, इसलिए शर्त टूट जाती है।",
        "set_hint": "एक अलग `seen` संग्रह रखें और लूप में नई सूची बनाएँ — आइटम तभी जोड़ें जब वह `seen` में न हो।",
        "set_fix": "तरीका: nums पर लूप, `seen` जाँचें, result में जोड़ें, फिर `seen` में डालें।",
        "set_recap": "Set डुप्लिकेट हटाता है पर क्रम नहीं रखता; क्रम के लिए लूप में seen ट्रैक करें।",
        "avgsum_gap": "स्टेप {i}: आपका जोड़ दी गई संख्याओं से मेल नहीं खाता — दोबारा जोड़ें।",
        "avgsum_hint": "संख्याओं को जोड़ियों में या उल्टे क्रम से दोबारा जोड़कर अपने योग से मिलाएँ।",
        "avgsum_fix": "सही तरीका: सब जोड़ें, फिर संख्याओं की गिनती से भाग दें। उत्तर: **{ans}**।",
        "avgsum_recap": "औसत = (सभी मानों का योग) ÷ (मानों की संख्या)।",
        "avgcount_gap": "स्टेप {i} में गलत संख्या से भाग दिया गया है। **मानों की गिनती** से भाग देना होता है।",
        "avgcount_hint": "गिनें कि प्रश्न में कितनी संख्याएँ हैं। भाजक ठीक वही गिनती होनी चाहिए।",
        "avgcount_fix": "सही उत्तर: **{ans}**।",
        "avgcount_recap": "औसत = (सभी मानों का योग) ÷ (मानों की संख्या)।",
        "pct_gap": "स्टेप {i} का मान प्रतिशत के नियम से नहीं निकलता।",
        "pct_hint": "\"प्रतिशत\" यानी \"प्रति सैकड़ा\"। पहले प्रतिशत को 100 से भाग देकर दशमलव बनाएँ, फिर संख्या पर लगाएँ।",
        "pct_fix": "सही उत्तर: **{ans}**।",
        "pct_recap": "N का p% = p ÷ 100 × N।",
        "unsupported": "ऑफ़लाइन मोड सिर्फ़ ये जाँचता है: रैखिक समीकरण (ax + b = c), प्रतिशत वृद्धि, क्रम बचाकर डुप्लिकेट हटाना, औसत और \"N का p%\"। किसी भी प्रश्न के लिए साइडबार में मुफ़्त Gemini API key डालें।",
    },
}


def _render(r, lang, reveal):
    M = MSG[lang]
    kind = r["kind"]
    fmt = dict(i=r.get("step"), s=", ".join(map(str, r["right"])), ans=r.get("answer", ""), fix=r.get("fix", ""))
    if kind == "ok":
        right, gap, hint, recap = M["ok_right"].format(**fmt), M["ok_gap"], M["ok_hint"], M["ok_recap"]
    else:
        right = M["some_right"].format(**fmt) if r["right"] else M["none_right"]
        gap = M[f"{kind}_gap"].format(**fmt)
        hint = M[f"{kind}_hint"].format(**fmt) if f"{kind}_hint" in M else ""
        recap = M[f"{kind}_recap"]
        if reveal:
            fixk = f"{kind}_fix"
            if fixk in M:
                hint += "\n\n" + M[fixk].format(**fmt)
    return (f"#### {M['right']}\n{right}\n\n#### {M['gap']}\n{gap}\n\n"
            f"#### {M['hint']}\n{hint}\n\n#### {M['recap']}\n{recap}")


def diagnose(question, attempt):
    """Structured result dict (ok, right, step, kind, ...) or None if unsupported."""
    for fn in (_linear, _growth, _dedupe, _average, _percent_of):
        r = fn(question, attempt)
        if r:
            return r
    return None


def analyze(question, attempt, lang="en", reveal=False):
    """Return markdown or None if unsupported. lang: 'en' | 'hi' | 'both'."""
    r = diagnose(question, attempt)
    if r is None:
        return None
    if lang == "both":
        return _render(r, "en", reveal) + "\n\n---\n\n" + _render(r, "hi", reveal)
    return _render(r, lang, reveal)


def unsupported(lang="en"):
    if lang == "both":
        return MSG["en"]["unsupported"] + "\n\n" + MSG["hi"]["unsupported"]
    return MSG[lang]["unsupported"]


def linear_params(question):
    """(a, b, c) for 'ax + b = c', else None. Used for the graph view."""
    m = re.search(r"(-?\d*\.?\d*)\s*x\s*([+-])\s*(\d+\.?\d*)\s*=\s*(-?\d+\.?\d*)", question)
    if not m:
        return None
    a = _f(m.group(1))
    if a == 0:
        return None
    return a, float(m.group(3)) * (1 if m.group(2) == "+" else -1), float(m.group(4))


def annotate(attempt, r):
    """Line-by-line status for the learner's own work: list of (line, status)
    where status is 'ok' | 'bad' | 'after' | 'plain'."""
    lines = [l.strip() for l in attempt.splitlines() if l.strip()]
    out = []
    for i, l in enumerate(lines, 1):
        if r["step"] == i:
            st = "bad"
        elif r["step"] is not None and i > r["step"]:
            st = "after"
        elif i in r["right"]:
            st = "ok"
        else:
            st = "plain"
        out.append((l, st))
    return out


def check_final(question, value):
    """Verify a final numeric answer WITHOUT revealing it. True/False, or None if unsupported."""
    try:
        v = float(str(value).replace("%", "").replace(",", "").strip())
    except ValueError:
        return None
    p = linear_params(question)
    if p:
        a, b, c = p
        return abs(a * v + b - c) < 1e-6
    q = question.replace(",", "")
    ma = re.search(r"(?:average|mean)\s+of\s+([^?]*)", q, re.I)
    if ma:
        nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", ma.group(1).replace(",", " "))]
        if len(nums) >= 2:
            return abs(sum(nums) / len(nums) - v) < 0.01
    mp = re.search(r"(\d+(?:\.\d+)?)\s*%\s*of\s*(\d+(?:\.\d+)?)", q, re.I)
    if mp:
        return abs(float(mp.group(1)) * float(mp.group(2)) / 100 - v) < 0.01
    m = re.search(r"from\D{0,6}(\d+(?:\.\d+)?).{0,40}?to\D{0,6}(\d+(?:\.\d+)?)", q, re.S | re.I)
    if m and "percent" in q.lower():
        old, new = float(m.group(1)), float(m.group(2))
        return abs((new - old) / old * 100 - v) < 0.01
    return None
