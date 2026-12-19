# AI Coding Workflow — Bug Analysis & Production Hardening

This case study documents how I used AI-assisted coding to build the data validation and LLM parsing layer for **Assignment AI-31 (Vocabulary Flashcard Builder)**, the **four real bugs** present in the initial AI-generated code, my step-by-step root-cause analysis, and the hardened production implementation in [`flashcard_validator.py`](flashcard_validator.py).

---

## 1. Initial Prompt Used to Generate the Code

```text
Write a Python module for my Streamlit Vocabulary Flashcard Builder using Pandas and Groq.
It should read an uploaded word_list.csv, track learned vs. unlearned progress, call Groq to get
2 example sentences and synonyms/antonyms in JSON, and check whether the AI used the same
meaning as the CSV.
```

---

## 2. Buggy AI-Generated Code (Initial Version)

```python
import json
import pandas as pd
from groq import Groq

def load_csv(uploaded_file):
    df = pd.read_csv(uploaded_file)  # Bug 1: No NaN sanitization, empty check, or strict column enforcement
    return df

def get_flashcard_data(api_key, df, word_index):
    row = df.iloc[word_index]
    client = Groq(api_key=api_key)

    # Bug 2: Sends the entire CSV summary and asks the LLM to compute counts instead of Pandas
    prompt = f"""
    Dataset summary: {df.to_dict(orient='records')}
    Count how many words are learned and unlearned, and generate 2 sentences + JSON synonyms for:
    {row['word']} ({row['meaning']}).
    """
    resp = client.chat.completions.create(model="openai/gpt-oss-20b", messages=[{"role": "user", "content": prompt}])

    # Bug 3: Assumes raw JSON; crashes whenever Groq returns ```json ... ``` fences or prose
    data = json.loads(resp.choices[0].message.content)

    # Bug 4: Naive word-overlap check lets polysemous 'crane' drift pass on "tall" and "long"
    overlap = set(row["meaning"].lower().split()) & set(data["meaning_used"].lower().split())
    data["verified"] = len(overlap) > 0
    return data
```

---

## 3. Root Cause Analysis (How Each Bug Failed in Testing)

1. **Bug 1 — Unhandled `NaN` Values & Empty Uploads:**
   - *How it was caught:* Uploading a CSV with a blank `meaning` cell or trailing empty line caused Pandas to store `float('nan')`. When passed to `.lower()`, Python crashed with `AttributeError: 'float' object has no attribute 'lower'`. Uploading an empty 0-byte CSV threw an unhandled `pd.errors.EmptyDataError`.
   - *Root cause:* The AI skipped `fillna("")`, whitespace stripping, empty-row filtering, and exact 5-column set comparison.
2. **Bug 2 — Letting the LLM Compute Counts & Leaking the Full Dataset:**
   - *How it was caught:* Testing on a 100-row CSV revealed two problems: sending `df.to_dict()` blew up token counts and violated the data-minimization constraint, and the LLM hallucinated `"learned": 23` when Pandas counted `20`.
   - *Root cause:* LLMs are probabilistic text predictors, not deterministic aggregators. All totals, percentages, and level filters must run in Pandas.
3. **Bug 3 — Markdown-Fenced JSON Crashing `json.loads()`:**
   - *How it was caught:* About 1 in 4 Groq responses wrapped valid JSON inside ```` ```json ... ``` ```` fences or added `"Here is your study pack:"` before `{`, raising `json.JSONDecodeError`.
   - *Root cause:* Calling `json.loads()` directly without stripping markdown fences or extracting the `{...}` JSON object inside a `try/except` block.
4. **Bug 4 — False-Positive Verification on Polysemous `crane`:**
   - *How it was caught:* When testing `crane` (*"a large tall wading bird with long legs and a long neck"*) against a simulated machine drift (*"a tall machine with a long arm for lifting heavy objects"*), the naive set intersection found `{"a", "tall", "with", "long"}` (`overlap = 4`), wrongly marking the drift as verified!
   - *Root cause:* Generic stopwords and physical adjectives (`tall`, `long`, `large`) were not excluded, and no Jaccard similarity threshold was enforced.

---

## 4. Fixed Production Code & Verification

All four issues are resolved in [`flashcard_validator.py`](flashcard_validator.py) (and mirrored in [`../mini_project/app.py`](../mini_project/app.py)):
- `load_and_validate_csv()` wraps `pd.read_csv()` in `try/except`, rejects missing/unexpected columns, fills `NaN` with `""`, strips whitespace, drops blank `word`/`meaning` rows, and normalizes `learned` to `"Yes"`/`"No"`.
- `compute_pandas_metrics()` calculates `total`, `learned`, `unlearned`, `completion_pct`, and per-level `breakdown` deterministically with Pandas.
- `parse_llm_json_response()` strips ```` ```json ```` fences, falls back to regex `{...}` extraction inside `try/except json.JSONDecodeError`, and returns clear error messages on empty or malformed payloads.
- `verify_meaning_consistency()` filters generic descriptors (`tall`, `long`, `object`, etc.) and checks `overlap > 0 and jaccard >= 0.15`, catching both `bank` (finance) and `crane` (machine) sense drift.

Run the built-in test suite:
```bash
python 3-AI-Coding/flashcard_validator.py
```
