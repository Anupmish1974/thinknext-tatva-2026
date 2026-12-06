from checker import analyze

def t(name, q, a, expect, lang="en", reveal=False):
    out = analyze(q, a, lang, reveal)
    ok = (out is not None) and expect in out
    print("PASS" if ok else "FAIL", name)
    assert ok, out

t("sign error", "Solve for x: 2x + 5 = 15", "Step 1: 2x = 15 + 5\nStep 2: 2x = 20\nStep 3: x = 10", "sign error")
t("sign hides answer", "Solve for x: 2x + 5 = 15", "Step 1: 2x = 20\nStep 2: x = 10", "x = 5", reveal=True)
assert "x = 5" not in analyze("Solve for x: 2x + 5 = 15", "Step 1: 2x = 20", "en", False)
t("correct", "Solve for x: 2x + 5 = 15", "Step 1: 2x = 10\nStep 2: x = 5", "No mistake")
t("minus form", "Solve for x: 3x - 4 = 11", "Step 1: 3x = 7\nStep 2: x = 7/3", "sign error")
t("growth base", "Revenue grew from ₹40,000 in Q1 to ₹50,000 in Q2. Calculate percentage growth.",
  "Step 1: Difference = 50000 - 40000 = 10000\nStep 2: Percentage growth = (10000 / 50000) * 100 = 20%", "starting")
t("growth ok", "Revenue grew from ₹40,000 in Q1 to ₹50,000 in Q2. Calculate percentage growth.",
  "Step 1: 10000\nStep 2: (10000 / 40000) * 100 = 25%", "No mistake")
t("dedupe set", "Write Python logic to remove duplicates from nums = [3, 1, 3, 2, 1] while keeping the original order.",
  "Step 1: Use set(nums) to remove duplicates.\nStep 2: Convert back with list(set(nums)).", "does **not guarantee")
t("hindi", "Solve for x: 2x + 5 = 15", "2x = 20", "चिह्न", "hi")
t("both", "Solve for x: 2x + 5 = 15", "2x = 20", "---", "both")
assert analyze("Explain photosynthesis", "plants eat sun") is None
print("all ok")

from checker import diagnose, annotate, check_final, linear_params
r = diagnose("Solve for x: 2x + 5 = 15", "Step 1: 2x = 15 + 5\nStep 2: 2x = 20\nStep 3: x = 10")
assert r["step"] == 2 and r["kind"] == "sign"
ann = annotate("Step 1: 2x = 15 + 5\nStep 2: 2x = 20\nStep 3: x = 10", r)
assert [s for _, s in ann] == ["plain", "bad", "after"], ann
assert check_final("Solve for x: 2x + 5 = 15", "5") is True
assert check_final("Solve for x: 2x + 5 = 15", "10") is False
assert check_final("Revenue grew from 40000 to 50000. Percentage growth?", "25%") is True
assert check_final("Explain photosynthesis", "5") is None
assert linear_params("Solve for x: 2x + 5 = 15") == (2.0, 5.0, 15.0)
print("extra ok")

# --- average & percent-of ---
t("avg count", "Find the average of 12, 15, 18, 20, 25", "Step 1: 12+15+18+20+25 = 90\nStep 2: 90 / 4 = 22.5", "wrong count")
t("avg sum", "Find the average of 12, 15, 18, 20, 25", "Step 1: 12+15+18+20+25 = 80\nStep 2: 80 / 5 = 16", "does not match")
t("avg ok", "Find the average of 12, 15, 18, 20, 25", "Step 1: 12+15+18+20+25 = 90\nStep 2: 90 / 5 = 18", "No mistake")
t("pct bad", "What is 15% of 240?", "Step 1: 15 * 240 = 3600\nStep 2: 3600 / 10 = 360", "per hundred")
t("pct ok", "What is 15% of 240?", "Step 1: 15/100 = 0.15\nStep 2: 0.15 * 240 = 36", "No mistake")
assert check_final("Find the average of 12, 15, 18, 20, 25", "18") is True
assert check_final("What is 15% of 240?", "36") is True and check_final("What is 15% of 240?", "360") is False
assert "= 18" not in analyze("Find the average of 12, 15, 18, 20, 25", "Step 2: 90 / 4 = 22.5", "en", False)
print("new rules ok")
