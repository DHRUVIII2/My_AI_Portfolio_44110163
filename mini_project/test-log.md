# Test Log — AI-31 Vocabulary Flashcard Builder

> **Execution Summary:** All 10 test cases below were verified against `app.py` and `data/word_list.csv` using automated Python + Streamlit `AppTest` checks, followed by live Groq API (`openai/gpt-oss-20b`) verification for standard words (`abundant`), polysemous edge cases (`bank`, `crane`), misspelt words (`accomodate`), and shuffled MCQ quizzes both locally (`http://localhost:8501`) and on Streamlit Community Cloud.

## 10 Test Cases

| Test # | Input / Scenario | Expected Result | Actual Result (Pass/Fail) | Notes |
| --- | --- | --- | --- | --- |
| T01 | Load `data/word_list.csv` | Loads >= 60 rows with exact 5 columns (`word`, `part_of_speech`, `meaning`, `level`, `learned`) | **Pass** | Loaded 100 rows (`36 Basic`, `34 Intermediate`, `30 Advanced`) with exact 5-column schema. |
| T02 | Pandas filter `level="Intermediate"`, `unlearned_only=True` | Returns only Intermediate unlearned rows; preview table shows sequential 1-based `#` index | **Pass** | Returned 29 Intermediate unlearned rows with clean `#` `1..29` index (`hide_index=True`). |
| T03 | Standard word `"abundant"` (`existing or available in large quantities`) | Returns 2 consistent sentences, JSON synonyms/antonyms, and passes meaning verification | **Pass** | Verified live with Groq: `✅ Verified Match`, 2 sentences, and `{"synonyms": [...], "antonyms": [...]}` JSON. |
| T04 | Edge case — polysemous words `"bank"` (river edge) & `"crane"` (wading bird) | Sentences and synonyms reflect exact CSV sense, not financial bank or construction crane | **Pass** | Verified live with Groq: `bank` generated riverbank sentences (`riverbank`, `river shore`) and `crane` generated wading-bird sentences (`heron`, `egret`, `stork`). |
| T05 | Simulated meaning drift on `"bank"` (finance) and `"crane"` (lifting machine) | Python `verify_meaning_consistency()` flags mismatch clearly | **Pass** | Both sense drifts caught and flagged with `⚠️ Meaning Mismatch` badge. |
| T06 | Edge case — misspelt word `"accomodate"` | Prompt prevents JSON breakage; app flags `is_misspelt=True` and shows `st.warning` (`"accommodate"`) | **Pass** | Verified live with Groq: returned valid JSON with `is_misspelt=True` and `suggested_spelling="accommodate"`. |
| T07 | Upload empty CSV file (`""`) | Clear `st.error` message without crashing | **Pass** | Returned `"The uploaded CSV file is empty. Please provide a valid word_list.csv file."`. |
| T08 | Upload CSV with missing or unexpected columns (`term,definition` or extra column) | Clear `st.error` listing missing/unexpected columns | **Pass** | Rejected invalid schemas cleanly without crashing. |
| T09 | MCQ fill-in-the-blank quiz for `["abundant", "adapt"]` with 1 hallucinated word injected | Only selected CSV words kept; 4 options shuffled; hallucinated word rejected | **Pass** | Kept 2 valid MCQ items, shuffled answer indices across `[0, 1, 2, 3]`, and rejected `fake_hallucinated_word`. |
| T10 | Streamlit UI: no sidebar key box, MCQ `index=None` (not pre-ticked), Flip Card & Mark Learned | Zero sidebar key inputs, `st.radio.value is None`, `is_flipped` toggles, learned increments | **Pass** | Verified via `streamlit.testing.v1.AppTest` and live browser interaction. |

---

## Prompt Improvement & Re-test

- **What was changed (1 prompt refinement):** In `FLASHCARD_SYSTEM_PROMPT` inside `app.py`, added explicit polysemy constraints (*"Never switch to an alternate meaning of a polysemous word (e.g., if 'bank' means 'land alongside a river', do NOT write sentences about money or finance; if 'crane' means 'wading bird', do NOT write about construction machinery)"*), added graceful JSON handling for misspelt words (`accomodate`), and required `"meaning_used"` + `"meaning_matches_csv"` in the JSON response.
- **Re-test & Honest Assessment:** Re-tested live against `bank` and `crane` (T04) as well as simulated drift (T05) and `accomodate` (T06). Requiring `meaning_used` alongside filtering generic physical adjectives (`tall`, `long`) in Python made drift detection deterministic, though transient empty responses from the LLM occasionally still require clicking **Generate AI Study Pack** once more (handled cleanly with an error alert rather than a crash).
