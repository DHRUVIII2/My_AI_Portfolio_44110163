# Presentation Slide Outline — AI-31 Vocabulary Flashcard Builder

**Presenter:** Dhruv Satyawali (Roll No: `44110163` · Software & Generative AI Developer)  
**Programme:** Generative AI Placement Training Programme (T.I.M.E.)  
**Deck Length:** 9 Slides (Estimated Demo Time: 7–8 Minutes)

---

## Slide 1: Title & Project Vision
- **Bullet Points:**
  - *AI-31: Vocabulary Flashcard Builder* — Study-Ready Flashcards, Meaning Verification & Revision Quizzes
  - Tech Stack: **Streamlit · Groq API (`openai/gpt-oss-20b`) · Pandas · Python**
  - Built for students preparing for verbal reasoning and competitive aptitude exams
- **Visual / Demo Cue:** Full-screen screenshot of the glassmorphic hero header and 4 top KPI cards (`Total Words: 100`, `Learned / Unlearned: 20 / 80`, `Completion %: 20.0%`, `Filtered Study Deck: 80`).
- **Speaker Notes:** Welcome everyone. Today I am presenting my AI-31 mini-project, the Vocabulary Flashcard Builder. The goal of this app is to convert a static vocabulary CSV into an interactive, meaning-verified active-recall studio powered by Pandas for deterministic analytics and the Groq API for contextual AI generation.

---

## Slide 2: The Problem with Static Word Lists & Unchecked LLMs
- **Bullet Points:**
  - Static CSV spreadsheets give definitions without natural example sentences or active self-testing
  - Standard LLMs frequently suffer from **polysemy drift** (e.g., interpreting `bank` as finance when the list means *river edge*)
  - Letting an LLM filter datasets or count progress introduces math errors and privacy bloat
- **Visual / Demo Cue:** Split graphic comparing a raw spreadsheet row (`bank | Noun | the sloping land alongside a river or stream`) against an unchecked LLM writing about a checking account.
- **Speaker Notes:** Students studying for verbal tests often memorize isolated definitions, which fails when words have multiple senses. Simply pasting words into a chatbot causes two major failures: sense drift on polysemous words and inaccurate progress tracking when the LLM tries to count or filter rows.

---

## Slide 3: System Architecture & Data Flow
- **Bullet Points:**
  - **Frontend & State:** Streamlit UI with `st.file_uploader`, `st.dataframe`, and `st.session_state` flip cards
  - **Deterministic Layer (Pandas):** Validates exact 5 columns, filters unlearned words by level, and computes all totals/percentages
  - **AI Layer (Groq API):** Receives only the active single row (or 2–6 selected quiz words) and returns strict JSON
- **Visual / Demo Cue:** Clean left-to-right pipeline diagram: `CSV Upload -> Pandas Validator & Filter -> Single-Row Groq Prompt -> Python Consistency & Quiz Check -> Interactive UI & CSV Export`.
- **Speaker Notes:** Here is the architecture. Notice the strict boundary: Pandas handles every calculation, filter, and schema check, while the Groq API (`openai/gpt-oss-20b`) only sees the minimum single-word context needed to write sentences, synonyms, antonyms, and quiz questions.

---

## Slide 4: Dataset Design & Strict 5-Column Validation
- **Bullet Points:**
  - 100 curated English words in `data/word_list.csv` (`36 Basic`, `34 Intermediate`, `30 Advanced`)
  - Exact schema: `word`, `part_of_speech`, `meaning`, `level`, `learned` (`Yes` / `No`)
  - Upload validator blocks empty files, missing/extra columns, and `NaN` cells with clear `st.error` alerts
- **Visual / Demo Cue:** Live view of the **Dataset & Analytics** tab showing the clean sequential `#` (`1, 2, 3...`) preview table and Pandas Level Breakdown table.
- **Speaker Notes:** To demonstrate defensive engineering, the CSV uploader sanitizes whitespace and `NaN` values and rejects any file missing required columns or containing unexpected columns. Filtered rows reset their index cleanly so students always see sequential `1, 2, 3` numbering.

---

## Slide 5: Critical AI Rule — Polysemy Guardrail & Meaning Verification
- **Bullet Points:**
  - Prompts explicitly lock the model to `csv_meaning` and require it to return `meaning_used` in JSON
  - Python `verify_meaning_consistency()` compares `meaning_used` vs. `csv_meaning` on core semantic tokens
  - UI renders **`✅ Verified Match`** when aligned or flags **`⚠️ Meaning Mismatch`** when drift occurs
- **Visual / Demo Cue:** Live Flashcard Studio demo flipping `bank` (river edge) and `crane` (wading bird) to display `Example Sentence 1:`, `Example Sentence 2:`, `Meaning Used:`, JSON `{"synonyms": [...], "antonyms": [...]}`, and the green **`✅ Verified Match`** badge.
- **Speaker Notes:** This is the core AI safeguard of the project. On the card back, we don't blindly trust the generated sentences—we ask the model to report the meaning it used, strip generic adjectives like "tall" or "long" in Python, and flag any mismatch visually.

---

## Slide 6: Edge Cases & Graceful Error Handling
- **Bullet Points:**
  - **Misspelt Inputs (`accomodate`):** Prompt instructs the LLM to set `is_misspelt: true` without breaking JSON, triggering a clean `st.warning`
  - **Malformed / Empty AI Replies:** Fence-stripping and `try/except json.JSONDecodeError` catch broken outputs gracefully
  - **Empty Level Filters:** Displays a helpful `st.warning` when all words in a level are marked learned
- **Visual / Demo Cue:** Screenshot of the `Spelling Notice` warning banner for `accomodate` and the `Empty CSV` error alert.
- **Speaker Notes:** Real users upload messy data and misspelled words. Instead of crashing with a Streamlit traceback, our prompt and Python parser catch spelling errors, empty API replies, and invalid CSVs with clear recovery messages.

---

## Slide 7: Fair Revision Quizzes & Real-Time Progress Export
- **Bullet Points:**
  - Select 2–6 filtered words to generate context-rich fill-in-the-blank 4-option MCQs
  - Options shuffle once at generation (`random.shuffle`) and render with `index=None`—never pre-ticking Option A
  - Python rejects any hallucinated word outside the selection, grades answers, and exports `word_list_updated.csv`
- **Visual / Demo Cue:** Live demo in the **Fill-in-the-Blank Quiz** tab showing unselected radio buttons, submitting an attempt, viewing the Python-computed score, and clicking **Download Updated CSV**.
- **Speaker Notes:** During QA we caught that Streamlit radio buttons pre-select Option A by default. By shuffling options once in `st.session_state` and setting `index=None`, students get a completely fair test, and every word marked learned updates the downloadable CSV immediately.

---

## Slide 8: Testing, Prompt Refinement & Responsible AI
- **Bullet Points:**
  - Executed 10 documented test cases in `test-log.md` covering schema errors, `bank`, `crane`, and `accomodate`
  - Documented prompt iteration (v1 → v2) adding explicit polysemy rules and `meaning_used` self-reporting
  - Responsible AI: 10-word dictionary synonym audit, non-offensive output rules, and secret hygiene (`.env` / Cloud Secrets)
- **Visual / Demo Cue:** Summary table highlighting the 10/10 test pass rate and the 10-word dictionary synonym verification log.
- **Speaker Notes:** Quality assurance combined automated `AppTest` regressions with live Groq verification. We also audited 10 sample words against dictionary synonyms and ensured zero API keys or PII are ever committed to GitHub.

---

## Slide 9: Live Deployment & Future Enhancements
- **Bullet Points:**
  - Live public app running on Streamlit Community Cloud (`mini_project/app.py`)
  - Roadmapped upgrades: spaced-repetition scheduling, audio pronunciation, Latin/Greek root hints, and persistent DB sync
  - Questions & Live Q&A
- **Visual / Demo Cue:** QR code / clickable link to `https://myaiportfolio44110163-munbhyenwkfdrz4bffvzcp.streamlit.app/` and GitHub repository.
- **Speaker Notes:** The app is live and publicly testable without any local setup. Next steps include adding spaced-repetition intervals and audio pronunciation. Thank you—I am happy to take your questions.
