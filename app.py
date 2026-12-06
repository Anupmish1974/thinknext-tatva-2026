import os
import streamlit as st

import html
from checker import analyze as offline_analyze, unsupported, diagnose, annotate, check_final, linear_params

st.set_page_config(page_title="ThinkNext — Stop Copying. Start Thinking.", page_icon="🧠", layout="wide")

st.markdown("""
<style>
.main-header {font-size:2.3rem;font-weight:800;color:#1E3A8A;margin-bottom:.2rem;}
.sub-header {font-size:1.05rem;color:#475569;margin-bottom:1.2rem;}
.badge {display:inline-block;padding:.25rem .65rem;font-size:.8rem;font-weight:600;color:#1D4ED8;
        background:#DBEAFE;border-radius:9999px;margin-bottom:.6rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="badge">AI Tutor · Hints, not answers</div>', unsafe_allow_html=True)
st.markdown('<div class="main-header">🧠 ThinkNext</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Stop Copying, Start Thinking — finds the exact step where you went wrong '
            'and gives the next hint, without spoiling the answer.</div>', unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []


def get_default_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return os.getenv("GEMINI_API_KEY", "")


with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.text_input("Gemini API Key (optional):", type="password", value=get_default_key(),
                            help="Free key: aistudio.google.com. Without it, offline mode checks 5 problem types.")
    subject = st.selectbox("Subject:", ["Mathematics", "Python / Coding", "Data Analytics", "General Reasoning"])
    guidance_level = st.radio("Guidance Mode:", ["Only Mistake & Next Hint (No Final Answer)",
                                                 "Detailed Step-by-Step Breakdown"])
    hint_strength = st.select_slider("Hint strength:", ["Gentle nudge", "Clear pointer", "Almost the step"],
                                     value="Clear pointer")
    language = st.selectbox("Feedback Language:", ["English", "Hindi (हिंदी)", "Bilingual (Hindi + English)"])
    st.divider()
    st.caption("Mode: **Live AI (Gemini)**" if api_key.strip() else "Mode: **Offline checker** (no key needed)")

lang_code = {"English": "en", "Hindi (हिंदी)": "hi", "Bilingual (Hindi + English)": "both"}[language]
reveal = guidance_level.startswith("Detailed")

SAMPLES = {
    "-- Custom Input --": ("", ""),
    "Math: Linear Equation (Sign Error)": ("Solve for x: 2x + 5 = 15",
                                           "Step 1: 2x = 15 + 5\nStep 2: 2x = 20\nStep 3: x = 10"),
    "Python: Remove Duplicates, Keep Order": (
        "Write Python logic to remove duplicates from nums = [3, 1, 3, 2, 1] while keeping the original order.",
        "Step 1: Use set(nums) to remove duplicates.\nStep 2: Convert back with list(set(nums))."),
    "Statistics: Average (wrong divisor)": ("Find the average of 12, 15, 18, 20, 25",
                                            "Step 1: 12 + 15 + 18 + 20 + 25 = 90\nStep 2: 90 / 4 = 22.5"),
    "Math: Percent of a number": ("What is 15% of 240?",
                                  "Step 1: 15 * 240 = 3600\nStep 2: 3600 / 10 = 360"),
    "Data: Percentage Growth": ("Revenue grew from ₹40,000 in Q1 to ₹50,000 in Q2. Calculate percentage growth.",
                                "Step 1: Difference = 50000 - 40000 = 10000\n"
                                "Step 2: Percentage growth = (10000 / 50000) * 100 = 20%"),
}

col1, col2 = st.columns(2, gap="large")

with col1:
    st.subheader("📝 Problem & Your Attempt")
    sample = st.selectbox("Quick sample:", list(SAMPLES))
    dq, da = SAMPLES[sample]
    question = st.text_area("1. Problem Statement:", value=dq, height=110, key=f"q_{sample}")

    # 🎙️ Voice input: speak your steps, Gemini transcribes them into the attempt box
    akey = f"a_{sample}"
    if hasattr(st, "audio_input"):
        voice = st.audio_input("🎙️ Or speak your steps (needs Gemini key):")
        if voice is not None:
            data = voice.getvalue()
            h = hash(data)
            if st.session_state.get("last_voice") != h:
                st.session_state["last_voice"] = h
                if api_key.strip():
                    try:
                        from google import genai
                        from google.genai import types
                        with st.spinner("Transcribing your voice..."):
                            tr = genai.Client(api_key=api_key.strip()).models.generate_content(
                                model="gemini-2.5-flash",
                                contents=["Transcribe this speech exactly (Hindi or English). "
                                          "Write each step on its own line. Return only the text.",
                                          types.Part.from_bytes(data=data, mime_type="audio/wav")]).text
                        prev = st.session_state.get(akey, da)
                        st.session_state[akey] = (prev + "\n" + tr).strip()
                    except Exception as e:
                        st.error(f"Voice transcription failed: {e}")
                else:
                    st.warning("Voice input needs a Gemini API key in the sidebar.")
    attempt = st.text_area("2. Your Step-by-Step Attempt:", value=da, height=150, key=akey)
    question, attempt = question[:2000], attempt[:3000]
    img = st.file_uploader("Or upload a photo of your handwritten work (needs Gemini key):",
                           type=["png", "jpg", "jpeg"])
    go = st.button("🔍 Analyze My Step & Think Next", type="primary", use_container_width=True)


def build_prompt():
    strength = {"Gentle nudge": "Give only a very light nudge (a guiding question).",
                "Clear pointer": "Point to the exact step and the rule involved, without computing it.",
                "Almost the step": "Describe the next step almost completely, but do not state the final answer."}[hint_strength]
    mode_rule = ("NEVER reveal the final answer or the fully corrected solution."
                 if not reveal else "You may show the corrected steps and the final answer.")
    return f"""You are ThinkNext, a Socratic tutor for {subject}. Help the learner think, not copy.
{mode_rule} {strength}
Reply in: {language}.

Problem:
{question or '(see the attached image)'}

Learner's attempt:
{attempt or '(see the attached image)'}

Respond in clean Markdown with exactly these 4 sections:
#### 1. ✅ What You Did Right
#### 2. ⚠️ Where the Mistake / Gap Is  (name the exact step; if all correct, say so)
#### 3. 💡 ThinkNext Hint (Your Next Step)
#### 4. 📘 Core Concept Recap
Keep it under 180 words."""


def run_gemini():
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=api_key.strip())
    contents = [build_prompt()]
    if img is not None:
        contents.append(types.Part.from_bytes(data=img.getvalue(), mime_type=img.type or "image/jpeg"))
    last = None
    for model in ("gemini-2.5-flash", "gemini-2.0-flash"):
        try:
            return client.models.generate_content(model=model, contents=contents).text
        except Exception as e:  # try the next model
            last = e
    raise last


def speak(md_text):
    """🔊 Read the feedback aloud with the browser's built-in voice (free, no key)."""
    import json
    import re
    import streamlit.components.v1 as components
    clean = re.sub(r"[#*`_>|-]+|[^\w\s.,:;?!()'%=+/ऀ-ॿ]", " ", md_text)
    clean = re.sub(r"\s+", " ", clean).strip()
    lang = "hi-IN" if lang_code == "hi" else "en-IN"
    components.html(f"""
    <button id="b" style="padding:8px 14px;border-radius:8px;border:1px solid #2563EB;
      background:#fff;color:#1D4ED8;font-weight:600;cursor:pointer">🔊 Read aloud</button>
    <button id="s" style="padding:8px 14px;border-radius:8px;border:1px solid #94A3B8;
      background:#fff;color:#475569;cursor:pointer">⏹ Stop</button>
    <script>
      const t = {json.dumps(clean)};
      document.getElementById('b').onclick = () => {{
        speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(t); u.lang = '{lang}'; u.rate = 0.95;
        speechSynthesis.speak(u);
      }};
      document.getElementById('s').onclick = () => speechSynthesis.cancel();
    </script>""", height=50)


def show_visuals(question, attempt, reveal):
    """Line-by-line marking of the learner's own work + (detailed mode) a graph."""
    r = diagnose(question, attempt)
    if r:
        style = {"ok": ("✅", "rgba(34,197,94,.15)", "#16a34a"),
                 "bad": ("❌", "rgba(239,68,68,.18)", "#dc2626"),
                 "after": ("⏸️", "rgba(148,163,184,.15)", "#94a3b8"),
                 "plain": ("▫️", "rgba(148,163,184,.10)", "#cbd5e1")}
        rows = "".join(
            f'<div style="padding:6px 10px;margin:4px 0;border-left:4px solid {style[k][2]};'
            f'background:{style[k][1]};border-radius:6px;font-family:monospace">'
            f'{style[k][0]} {html.escape(line)}</div>' for line, k in annotate(attempt, r))
        st.markdown("**🖍️ Your work, checked line by line**")
        st.markdown(rows, unsafe_allow_html=True)
        st.caption("❌ first wrong step · ⏸️ steps built on it · ✅ verified correct")
    p = linear_params(question)
    if reveal and p:
        import pandas as pd
        a, b, c = p
        x0 = (c - b) / a
        xs = [x0 - 6 + 0.5 * i for i in range(25)]
        df = pd.DataFrame({f"y = {a:g}x + {b:g}": [a * x + b for x in xs],
                           f"y = {c:g}": [c] * len(xs)}, index=xs)
        with st.expander("📈 See it on a graph (Detailed mode)"):
            st.line_chart(df)
            st.caption("The two lines meet at the solution of the equation.")


with col2:
    st.subheader("🎯 Analysis & Next Hint")
    if go:
        if not (question.strip() and attempt.strip()) and img is None:
            st.warning("Enter the problem and your attempt (or upload a photo with a Gemini key).")
        else:
            used = "Live AI"
            result = None
            if api_key.strip():
                try:
                    with st.spinner("Analyzing your reasoning..."):
                        result = run_gemini()
                except Exception as e:
                    st.error(f"Gemini error: {e}. Falling back to offline checker.")
            elif img is not None:
                st.warning("Photo analysis needs a Gemini API key. Add one in the sidebar.")
            if result is None and img is None:
                used = "Offline"
                result = offline_analyze(question, attempt, lang_code, reveal) or unsupported(lang_code)
            if result:
                with st.container(border=True):
                    st.markdown(result)
                speak(result)
                show_visuals(question, attempt, reveal)
                st.caption(f"Engine: {used}. Fix the step, edit your attempt on the left and analyze again.")
                st.session_state.history.append({"subject": subject, "question": (question or "Photo")[:70],
                                                 "mode": used})
    else:
        st.info("Pick a quick sample or type your own, then click **Analyze**.")

    st.divider()
    final = st.text_input("✔️ Think you have the answer? Check it (no spoilers):", key="final_ans")
    if final.strip():
        verdict = check_final(question, final)
        if verdict is None:
            st.caption("Final-answer check works for equations and percentage-growth problems.")
        elif verdict:
            st.success("✅ Correct — you solved it yourself!")
        else:
            st.error("❌ Not yet. Re-check the flagged step and try again.")

if st.session_state.history:
    st.divider()
    st.subheader("📊 Session Practice Tracker")
    st.caption(f"Attempts analyzed this session: **{len(st.session_state.history)}**")
    for i, h in enumerate(reversed(st.session_state.history), 1):
        st.write(f"**{i}. [{h['subject']}]** {h['question']}… — *{h['mode']}*")
