# Stakeholder Progress Update Email

**Subject:** Milestone Update: AI-31 Vocabulary Flashcard Builder — Live Deployment & Portfolio Fixes Complete  
**From:** Dhruv Satyawali (`dhruvsatyawali960@gmail.com` | Roll No: `44110163`)  
**To:** Placement Training & Evaluation Team, T.I.M.E. Chennai (`campustraining_chn@time4education.com`)  
**Date:** December 19, 2026  

---

Dear T.I.M.E. Campus Training & Evaluation Team,

Thank you for your detailed evaluation report on my Generative AI portfolio (`My_AI_Portfolio_44110163`). I am writing to share an update on the live **AI-31: Vocabulary Flashcard Builder** application and the comprehensive updates I have completed across the repository.

### 1. Project & Live App Status
The **Vocabulary Flashcard Builder** (`mini_project/app.py`) is deployed publicly on Streamlit Community Cloud and running end-to-end with the Groq API (`openai/gpt-oss-20b`):
- **Live URL:** `https://myaiportfolio44110163-munbhyenwkfdrz4bffvzcp.streamlit.app/`
- **Core Capabilities:** Strict 5-column CSV validation (`word, part_of_speech, meaning, level, learned`), Pandas-only progress metrics and level filtering across 100 curated words, flip-style flashcards using `st.session_state`, structured JSON synonyms/antonyms, shuffled 4-option MCQs (`index=None`), and downloadable progress CSV exports.

### 2. Key Technical Challenges Resolved
During testing and your review cycle, I identified and resolved three important engineering challenges:
1. **Polysemy Drift & False-Positive Verification:** On multi-meaning words such as `bank` (*river edge*) and `crane` (*wading bird*), the LLM occasionally drifted toward dominant financial or machinery meanings, while generic adjectives (`tall`, `long`) masked the drift in simple token-overlap checks. I tightened the system prompt with explicit polysemy constraints, excluded generic descriptors from token comparison, and enforced a Jaccard threshold (`>= 0.15`) so mismatches are cleanly flagged with a **`⚠️ Meaning Mismatch`** badge while aligned results display **`✅ Verified Match`**.
2. **Defensive JSON Parsing & Rate-Limit Resilience:** Because LLMs occasionally wrap JSON inside markdown fences or return transient empty payloads under load, I implemented fence-stripping and regex fallback extraction inside `try/except json.JSONDecodeError`, returning clear UI alerts (`st.error` / `st.warning`) without crashing the app, alongside graceful spelling warnings for inputs such as `accomodate`.
3. **Quiz Fairness & Cloud Path Resolution:** Updated the revision quiz to shuffle options once at generation with `index=None` (preventing Option A from being pre-selected), reset filtered preview row numbers (`1, 2, 3...`), and anchored dataset loading to `__file__` so `mini_project/app.py` locates `data/word_list.csv` reliably on Streamlit Cloud.

### 3. Portfolio Checklist Updates & Next Steps
To address every gap flagged in the December 17 portfolio report, I also completed a full overhaul of the repository:
- Added a root **`README.md`** with my profile, course details, categorized skills, and a complete directory table.
- Consolidated all prompt work into **`2-Prompt-Templates/`** with 5 detailed Before/After prompt case studies and 10-point evaluation rubrics.
- Added **`3-AI-Coding/`** (`flashcard_validator.py` + `README.md`) documenting buggy AI-generated code, root-cause analysis, and passing regression tests.
- Added standalone workplace deliverables in **`4-Productivity/`** (`meeting-summary.md`, `client-update-email.md`, `presentation-outline.md`) and a first-person reflection essay in **`5-Reflection/reflection.md`**.

Please let me know if you would like a live walkthrough of the updated repository or any additional test artifacts. Thank you again for your feedback and guidance.

Warm regards,  
**Dhruv Satyawali**  
Roll Number: `44110163` | Software & Generative AI Developer  
Generative AI Placement Training Programme (T.I.M.E.)
