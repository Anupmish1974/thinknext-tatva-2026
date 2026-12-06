# TATVA – National Hackathon 2026 Submission (Open PS, Individual)

## Title
ThinkNext — Stop Copying, Start Thinking (an AI tutor that gives hints, not answers)

## Problem I chose
When students get stuck on one step, AI chatbots often hand over the whole solution, so they copy instead of learn. Paid tutoring is not affordable for everyone.

## What it does
You enter a problem and your own step-by-step attempt: typed, spoken aloud, or as a photo of handwritten work. ThinkNext marks your work line by line (verified / first wrong step / steps built on the error), explains what you did right, gives the next hint without revealing the answer, and recaps the concept. You can tune hint strength, switch to a detailed mode (with a graph for equations), get feedback in English, Hindi or both, hear it read aloud, and check your final answer with a no-spoiler yes/no.

## How I built it
Main demo is a single-file web app (HTML/CSS/JS, no backend) hosted on GitHub Pages; a Streamlit version (Python) is also included. Both share the same checker logic, ported and tested in each language.

Streamlit details: Python + Streamlit UI. Google Gemini (2.5-flash with fallback model) for live analysis, handwritten-image input and voice transcription; browser speech synthesis for read-aloud. A rule-based offline checker (checker.py) verifies linear equations, percentage growth, averages, "p% of N" and order-preserving de-duplication, so the app gives real step-level feedback even without an API key. Tests and a 600-case benchmark (600/600 on synthetic attempts) are in the repo.

## Challenges
Making hints specific enough to help without spoiling the answer; keeping the demo dependable without an API key (offline checker); making the final-answer check give a yes/no without leaking the solution.

## Accomplishments
Genuine step-level error detection offline (sign errors, wrong percentage base, set() losing order), line-by-line marking of the learner's own work, bilingual feedback, voice and handwritten input, free deployment.

## Limitations
Offline mode covers five problem types; other problems need a Gemini key. LLM hints can be imperfect.

## What's next
Hands-free voice conversation, PDF worksheet annotation, more offline subjects, learning-progress analytics.

## Built with
Python, Streamlit, Google Gemini API, pandas

## Links to paste
- Live demo (web app): https://thinknext-tatva-2026-2prbbpwmzd2a8sg6fddrsx.streamlit.app/
- Source code: https://github.com/Anupmish1974/thinknext-tatva-2026
- Demo video: https://youtu.be/HpnunZVu70o

## Cover image
doc/banner.png (1600x500) can be used as the submission cover.
