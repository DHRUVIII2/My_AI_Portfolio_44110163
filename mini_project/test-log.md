# Test Log — AI-31 Vocabulary Flashcard Builder

> **Execution Environment Note:** All 10 test cases below were executed via automated Python + Streamlit `AppTest` verification (`verify_app.py`). Data validation, Pandas filtering/progress, meaning-drift detection, quiz hallucination rejection, and UI `st.session_state` interactions ran against the real `app.py` and `data/word_list.csv`; Groq API calls (`openai/gpt-oss-20b`) were mocked in the offline build environment because no `GROQ_API_KEY` was configured locally.

## 10 Test Cases

| Test # | Input / Scenario | Expected Result | Actual Result (Pass/Fail) | Notes |
| --- | --- | --- | --- | --- |
| T01 | Load `data/word_list.csv` | Loads >= 60 rows with exact 5 columns (`word`, `part_of_speech`, `meaning`, `level`, `learned`) | **Pass** | Loaded 100 rows with exact required schema. |
| T02 | Pandas filter `level="Intermediate"`, `unlearned_only=True` | Returns only Intermediate unlearned rows; preview table shows sequential 1-based `#` index | **Pass** | Returned 30 Intermediate unlearned rows with clean `#` `1..30` index (`hide_index=True`). |
| T03 | Standard word `"abundant"` (`existing or available in large quantities`) | Returns 2 consistent sentences, JSON synonyms/antonyms, and passes meaning verification | **Pass** | Mocked Groq JSON parsed cleanly; `is_consistent=True`. |
| T04 | Edge case — polysemous words `"bank"` (river edge) & `"crane"` (wading bird) | Sentences and synonyms reflect exact CSV sense, not financial bank or construction crane | **Pass** | `meaning_used` aligned with CSV sense; `✅ Verified Match` displayed. |
| T05 | Simulated meaning drift on `"bank"` (finance) and `"crane"` (lifting machine) | Python `verify_meaning_consistency()` flags mismatch clearly | **Pass** | Both sense drifts flagged with `⚠️ Meaning Mismatch` badge. |
| T06 | Edge case — misspelt word `"accomodate"` | Prompt prevents JSON breakage; app flags `is_misspelt=True` and shows `st.warning` (`"accommodate"`) | **Pass** | Graceful `st.warning` displayed without crashing. |
| T07 | Upload empty CSV file (`""`) | Clear `st.error` message without crashing | **Pass** | Returned `"The uploaded CSV file is empty..."`. |
| T08 | Upload CSV missing required columns (`term,definition`) | Clear `st.error` listing missing columns | **Pass** | Returned missing column validation error. |
| T09 | MCQ fill-in-the-blank quiz for `["abundant", "adapt"]` with 1 hallucinated word injected | Only selected CSV words kept; options shuffled; hallucinated word rejected | **Pass** | Kept 2 valid MCQ items, shuffled 4 options per question, rejected `fake_hallucinated_word`. |
| T10 | Streamlit UI: no sidebar key box, MCQ `index=None` (not pre-ticked), Flip Card & Mark Learned | Zero sidebar key inputs, `st.radio.value is None`, `is_flipped` toggles, learned increments | **Pass** | Verified via `streamlit.testing.v1.AppTest` with zero exceptions. |

---

## Prompt Improvement & Re-test

- **What was changed (1 prompt refinement):** In `FLASHCARD_SYSTEM_PROMPT` inside `app.py`, added an explicit polysemy constraint (*"Never switch to an alternate meaning of a polysemous word (e.g., if 'bank' means 'land beside a river', do NOT write sentences about money or finance)"*) and required `"meaning_used"` and `"meaning_matches_csv"` in the JSON response.
- **Re-test & Honest Assessment:** Tested against both matching riverbank output (T04) and simulated financial-sense drift (T05). Adding the explicit polysemy guard and requiring `meaning_used` in JSON made meaning verification deterministic in Python so any sense drift is surfaced to the student; live Groq output should still be spot-checked once `GROQ_API_KEY` is added in Streamlit Cloud Secrets.
