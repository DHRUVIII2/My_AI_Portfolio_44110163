# AI-31: Vocabulary Flashcard Builder ✨

A glassmorphic **Streamlit + Groq API + Pandas** web application that turns a vocabulary CSV into interactive flip-style flashcards, meaning-verified AI example sentences, JSON synonyms/antonyms, and fill-in-the-blank revision quizzes.

---

## 1. Problem & Dataset Source

Students preparing for aptitude and verbal tests need active-recall flashcards and contextual examples rather than static word lists. A common LLM failure mode is **meaning drift** on polysemous words (for example, writing banking sentences when the CSV defines `bank` as *the sloping land beside a river or stream*).

- **Dataset:** [`data/word_list.csv`](data/word_list.csv) (generated reproducibly by [`generate_data.py`](generate_data.py))
- **Size & Schema:** **100 curated English vocabulary rows** (exceeding the 60-row minimum) across `Basic` (35), `Intermediate` (35), and `Advanced` (30) levels, including polysemous edge cases (`bank`, `bark`, `crane`, `date`, `light`, `match`, `seal`, `spring`).
- **Columns:** `word`, `part_of_speech`, `meaning`, `level`, `learned` (`Yes` / `No`).

---

## 2. AI Workflow & Prompts

All prompts are documented in [`prompts/prompts.md`](prompts/prompts.md).

1. **CSV Upload & Pandas Validation:** `st.file_uploader` (or built-in `data/word_list.csv`) loads the dataset into Pandas, checks all 5 required columns, and blocks empty/malformed files with clear `st.error` messages.
2. **Pandas Filtering & Progress Tracking:** Level filtering (`All`, `Basic`, `Intermediate`, `Advanced`), unlearned-only filtering, counts, and mastery percentages are computed **100% in Pandas** — never by the LLM.
3. **Single-Row Groq Study Pack:** Only the active flashcard row (`word`, `part_of_speech`, `meaning`, `level`) is sent to Groq (never the entire CSV) to generate 2 example sentences, `meaning_used`, `synonyms`, and `antonyms` as strict JSON.
4. **Critical AI Rule — Meaning Consistency Verification:** Python compares the AI's returned `meaning_used` against the CSV `meaning` (`verify_meaning_consistency`) and displays either **Meaning Verified ✓** or **Meaning Mismatch Flagged ⚠**.
5. **Quiz Generation & Anti-Hallucination Check:** Only the 2–6 user-selected words are sent to Groq for fill-in-the-blank questions. Python (`validate_quiz_items`) rejects any invented word not in the selected Pandas rows and grades answers deterministically.
6. **Flip Flashcards & CSV Export:** Uses `st.session_state` for flip state, card navigation, learned-status toggling, and downloading `word_list_updated.csv`.

---

## 3. Model Used

- **Provider:** Groq API
- **Model:** `openai/gpt-oss-20b`
- **API Key Handling:** Loaded safely from `st.secrets["GROQ_API_KEY"]` or `.env` (`os.getenv("GROQ_API_KEY")`) with zero hardcoded or committed secrets (see [`.env.example`](.env.example)).

---

## 4. Test Results Summary

Full details are recorded in [`test-log.md`](test-log.md):
- **10 / 10 automated verification checks passed** covering CSV validation (empty & missing-column errors), Pandas filtering/counts, standard & polysemous word handling (`bank`), simulated meaning-drift detection, misspelt word flagging (`occassion`), quiz hallucination rejection, and Streamlit `AppTest` flip/learned interactions (Groq API calls mocked in the offline test environment).

---

## 5. Prompt Improvement & Re-test

- **Change:** Tightened `FLASHCARD_SYSTEM_PROMPT` in [`app.py`](app.py) to explicitly forbid switching to alternate meanings of polysemous words (citing `bank` as an example) and required `meaning_used` + `meaning_matches_csv` in the JSON schema.
- **Result:** Enabled deterministic Python comparison between `csv_meaning` and `meaning_used`, catching sense drift cleanly during re-testing (T04 & T05 in [`test-log.md`](test-log.md)).

---

## 6. Responsible AI Checks

- **10-Word Dictionary Synonym Verification:** Sampled 10 words from `data/word_list.csv` against standard dictionary definitions (`abundant`: *plentiful, ample*; `adapt`: *adjust, acclimate*; `alleviate`: *ease, mitigate*; `ambiguous`: *unclear, equivocal*; `bank` [river]: *shore, riverbank*; `benevolent`: *kind, charitable*; `candid`: *frank, forthright*; `ephemeral`: *fleeting, transient*; `pragmatic`: *practical, realistic*; `ubiquitous`: *omnipresent, pervasive*).
- **Non-Offensive Outputs:** System prompts enforce respectful, aptitude/academic-ready example sentences.
- **Privacy & Data Minimization:** Never sends the full CSV to the LLM; includes a UI notice reminding users not to upload personal or confidential data.

---

## 7. Run Locally & Live Deployment

### Run Locally
```bash
pip install -r requirements.txt
# Add GROQ_API_KEY="gsk_..." to .streamlit/secrets.toml or .env
streamlit run app.py
```

### Live App Link (Streamlit Community Cloud)
- **Main file path:** `mini_project/app.py` (branch `main`)
- **Live URL:** *[Deploy on share.streamlit.io with `main` branch → `mini_project/app.py` and add `GROQ_API_KEY` in App Secrets, then paste URL here]*
