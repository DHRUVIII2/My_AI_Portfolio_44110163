# Sprint Review & Architecture Sync — AI-31 Vocabulary Flashcard Builder

- **Date:** December 7, 2026
- **Project:** AI-31 Vocabulary Flashcard Builder (`Streamlit + Groq API + Pandas`)
- **Meeting Type:** Milestone 2 Architecture & QA Review
- **Attendees:**
  - **Dhruv Satyawali** — Software & Generative AI Developer (Project Owner)
  - **Dineshkumar** — Placement Training Mentor & Evaluator (T.I.M.E.)
  - **Priya Nair** — Peer QA Reviewer (Verbal & Edge-Case Testing)
  - **Rohan Verma** — Deployment & Git Hygiene Reviewer

---

## 1. Sprint Summary & Demo Recap
The team reviewed the functional build of the **Vocabulary Flashcard Builder** running on Streamlit with a 100-word dataset (`data/word_list.csv`: 36 Basic, 34 Intermediate, 30 Advanced). The live demo verified CSV ingestion, Pandas-computed progress metrics, flip-style flashcards using `st.session_state`, Groq API (`openai/gpt-oss-20b`) study-pack generation, and CSV export (`word_list_updated.csv`).

---

## 2. Key Architectural Decisions
1. **Strict Separation Between Deterministic Math and LLM Generation:** All totals, learned/unlearned counts, completion percentages, level breakdowns, and quiz grading remain 100% inside Pandas/Python (`compute_progress_stats`), never delegated to the LLM.
2. **Single-Row Data Minimization:** Groq prompts only receive the active flashcard row (or 2–6 user-selected quiz words) rather than the full 100-row CSV, reducing token overhead and protecting dataset privacy.
3. **Meaning-Mismatch Guardrail (`✅ Verified Match` vs. `⚠️ Meaning Mismatch`):** Every flashcard prompt requires the LLM to echo `meaning_used` in JSON so Python can flag sense drift on polysemous words (`bank`, `crane`).
4. **Backend-Only Secret Resolution:** Removed any optional frontend API key input box from the UI. `GROQ_API_KEY` is read strictly from `st.secrets` or `.env` locally and Streamlit Cloud Secrets in production.

---

## 3. Blockers & Risks Identified During QA
1. **Polysemy False Match on `crane`:** Generic words (`"tall"`, `"long"`) caused the initial overlap checker to falsely pass a construction-machine definition against the wading-bird definition. *Resolution:* Exclude generic physical descriptors from `STOPWORDS` and enforce `jaccard >= 0.15`.
2. **Quiz Fairness & Radio Pre-Selection:** `st.radio` defaulted to `index=0`, pre-selecting Option A on every newly generated MCQ, while unfiltered DataFrame indices (`18, 20, 22...`) leaked into the dataset preview table. *Resolution:* Shuffle options once on generation, pass `index=None` to `st.radio`, and add a 1-based `#` column with `hide_index=True`.
3. **Subfolder Path Resolution on Streamlit Cloud:** Running `mini_project/app.py` from the repository root broke relative `"data/word_list.csv"` loading. *Resolution:* Resolve paths via `os.path.dirname(os.path.abspath(__file__))`.

---

## 4. Action Items

| # | Action Item | Owner | Priority | Target Deadline | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Update `generate_data.py` and `word_list.csv` so `bank` (river edge) and `crane` (wading bird) are clearly testable | Dhruv Satyawali | High | Dec 7, 2026 | Done |
| 2 | Patch `verify_meaning_consistency()` stopwords, `st.radio(index=None)`, and `BASE_DIR` CSV path in `mini_project/app.py` | Dhruv Satyawali | High | Dec 7, 2026 | Done |
| 3 | Execute 10-case QA matrix (`bank`, `crane`, `accomodate`, empty/malformed CSVs) and log prompt v1→v2 results in `test-log.md` | Priya Nair & Dhruv Satyawali | High | Dec 7, 2026 | Done |
| 4 | Verify `.env` and `.streamlit/secrets.toml` are excluded from Git, deploy `mini_project/app.py` on Streamlit Cloud, and verify in Incognito | Rohan Verma & Dhruv Satyawali | Critical | Dec 7, 2026 | Done |
| 5 | Complete portfolio documentation (`README.md`, `2-Prompt-Templates/`, `3-AI-Coding/`, `4-Productivity/`, `5-Reflection/`) for final evaluation | Dhruv Satyawali | High | Dec 19, 2026 | In Progress |
