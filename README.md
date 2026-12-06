![ThinkNext banner](docs/banner.png)

# 🧠 ThinkNext — AI-Powered Step-by-Step Learning & Mistake Analyzer

> **Stop Copying, Start Thinking.** An AI-powered pedagogical web application that identifies where a learner went wrong in their step-by-step attempt and guides them with targeted hints instead of giving away the final answer.

---

## 🌐 Two ways to run
- **Web app (main demo): `index.html`** — a single file, runs fully in the browser, no server. Host free on GitHub Pages (Settings → Pages → main). Offline checker works for everyone; voice input (Chrome), handwriting photos and Gemini AI work after pasting a free Gemini key (kept in your browser only).
- **Streamlit app: `app.py`** — same idea with a Python backend; put `GEMINI_API_KEY` in Streamlit Secrets so every visitor gets full AI analysis.

## 🚀 Overview & Problem Statement
Students and self-learners often rely on AI tools that immediately reveal the final answer, leading to passive copying rather than real conceptual understanding. **ThinkNext** solves this problem by acting as a step-by-step AI mentor. When a user enters a problem statement along with their own attempt, ThinkNext evaluates each step, highlights logical, sign, or formula errors, and provides the exact **next hint** needed to solve the problem independently.

---

## ✨ Key Features
- **Step-by-Step Mistake Detection:** Pinpoints the exact step where a calculation, logic, or sign error occurred.
- **Anti-Copying Hint Engine:** Offers two modes—*Only Mistake & Next Hint (No Final Answer)* to encourage active thinking, and *Detailed Step-by-Step Breakdown*.
- **Multi-Domain Support:** Supports **Mathematics**, **Python / Coding**, **Data Analytics**, and **General Reasoning**.
- **Multilingual Feedback:** Supports English, Hindi, and Bilingual (Hindi + English) mentoring.
- **Offline Checker (no API key needed):** Real rule-based analysis for linear equations, percentage growth, averages, "p% of N" and order-preserving de-duplication, so evaluators get genuine, input-specific feedback instantly.
- **Handwritten Photo Upload:** Upload a photo of your work; Gemini vision reads it and hints (needs a key).
- **Voice AI:** 🎙️ speak your steps (Gemini transcribes Hindi/English) and 🔊 listen to the hint read aloud (browser voice, free).
- **Work Checked Line-by-Line:** Your own steps are marked ✅ verified, ❌ first wrong step, ⏸️ steps built on the error.
- **No-Spoiler Final Check:** Enter your final answer and get only ✅/❌ — never the solution.
- **Graph View (Detailed mode):** Linear equations are plotted so you can see where the two sides meet.
- **Hint Strength Control:** Gentle nudge / Clear pointer / Almost the step.
- **Session Practice Tracker:** Tracks analyzed problems during a study session.

---

## 🧩 How it works
```mermaid
flowchart LR
  A[Typed steps / voice / photo] --> B{Gemini key?}
  B -- yes --> C[Gemini: Socratic prompt<br/>mode + hint strength + language]
  B -- no --> D[Offline rule checker<br/>checker.py]
  C --> E[4-part feedback]
  D --> E
  A --> F[Line-by-line marking<br/>✅ ❌ ⏸️]
  E --> G[Read aloud · graph · no-spoiler final check]
  F --> G
```

## 🛠️ Tech Stack
- **Frontend & Web Framework:** Python, Streamlit (Custom CSS styling)
- **AI / LLM Engine:** Google Gemini API (`gemini-2.5-flash` via `google-genai` SDK)
- **Deployment:** Streamlit Community Cloud / Render

---

## 📂 Project Structure
```text
ThinkNext/
├── app.py                  # Streamlit web app (UI + Gemini)
├── checker.py              # Offline rule-based step checker
├── test_checker.py         # Unit tests: python test_checker.py
├── benchmark.py            # Accuracy benchmark: python benchmark.py
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── SUBMISSION_DETAILS.md   # Ready-to-use hackathon submission write-up
├── .gitignore              # Git ignore rules
└── .streamlit/
    └── config.toml         # Clean web theme configuration
```

---

## ⚙️ How to Run Locally

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the web app:**
   ```bash
   streamlit run app.py
   ```

3. **Use the app:**
   - Open the local URL shown in the terminal (`http://localhost:8501`).
   - Enter your Gemini API key in the sidebar (or leave blank to test with Built-in Demo Mode).
   - Select a quick sample or enter your own problem and step-by-step attempt, then click **Analyze My Step & Think Next**.

---
## ☁️ Deploy (free)
1. Push this folder to a public GitHub repo.
2. share.streamlit.io → New app → pick repo → main file `app.py`.
3. (Optional) Advanced settings → Secrets: `GEMINI_API_KEY = "your-key"` so the live demo uses real AI.

## 📏 Evaluation
- `python test_checker.py` → unit tests for all offline rules (EN/HI, hint vs detailed, no-spoiler).
- `python benchmark.py` → 600 randomly generated attempts — 300 linear equations (correct / sign error / arithmetic slip) and 300 average / percent-of problems: **600/600 classified correctly** (synthetic data, rule-based checker only). Live Gemini mode is not benchmarked.

## ⚠️ Limitations (honest)
Offline mode covers only five problem types (linear equation, percentage growth, average, p% of N, order-preserving de-dupe); everything else needs a Gemini key. LLM hints can occasionally be wrong or reveal too much; Hint-only mode reduces but cannot guarantee that. Handwriting/voice quality depends on Gemini.

## 🧭 Design choices
ThinkNext is a text-first tutor: it grades *your written steps* (not a chat), works offline for core cases, supports Hindi/bilingual feedback, and lets you tune hint strength. Free to run on Streamlit Cloud with an optional free Gemini key.
