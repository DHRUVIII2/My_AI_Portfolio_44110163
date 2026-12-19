# Prompt Engineering Portfolio — 5 Before/After Case Studies

This directory consolidates all prompt engineering artifacts from my Generative AI training and **Assignment AI-31: Vocabulary Flashcard Builder**. Earlier training deliverables (tool comparisons, hallucination audit, token calculations, task decomposition, and raw JSON formatting PDFs) are preserved inside [`original-pdfs/`](original-pdfs/).

---

## Evaluation Summary Table

| # | Domain / Task | Before Score | After Score | Core Engineering Upgrade |
| --- | --- | --- | --- | --- |
| 1 | SQL Query Generation (Vocabulary Mastery Analytics) | 4.0 / 10 | 9.5 / 10 | Added exact table DDL, dialect (`PostgreSQL`), `NULLIF` zero-division guard, and output-only formatting |
| 2 | Python Pandas Data Validation | 3.5 / 10 | 9.5 / 10 | Specified exact 5-column schema, `NaN` sanitization, `Yes`/`No` normalization, and tuple return contract |
| 3 | JSON Schema Extraction for Flashcards (Polysemy Lock) | 4.0 / 10 | 9.5 / 10 | Added polysemy rules (`bank`, `crane`), misspelled-word JSON fallback, few-shot example, and `meaning_used` field |
| 4 | Technical Bug Diagnosis (`verify_meaning_consistency` & MCQ Bias) | 4.5 / 10 | 9.5 / 10 | Supplied failing inputs, exact traceback/behavior, and required root-cause + patch + regression test |
| 5 | Study Quiz Generation (Shuffled 4-Option MCQ) | 3.5 / 10 | 9.0 / 10 | Enforced `______` blank syntax, same-POS distractors, few-shot JSON schema, and input-only word grounding |

---

## 1. SQL Query Generation — Vocabulary Mastery & Level Breakdown

### Context / Use Case
Generating a reporting SQL query to summarize student vocabulary mastery (`total_words`, `learned_count`, `unlearned_count`, and `completion_pct`) grouped by `level` (`Basic`, `Intermediate`, `Advanced`) for analytics parity with the Pandas dashboard.

### Before (Initial Weak Prompt)
```text
Write an SQL query to count learned words and calculate completion percentage by difficulty level from my vocabulary table.
```

### Actual Weak Output / Failure Mode
- Assumed nonexistent column names (`difficulty`, `is_completed` boolean instead of `level` and `learned` `'Yes'`/`'No'`).
- Divided `SUM(...) / COUNT(*)` using integer division, returning `0` in PostgreSQL/SQLite instead of a decimal percentage, and lacked a `NULLIF(..., 0)` guard for empty tables.
- Omitted deterministic ordering across `Basic`, `Intermediate`, `Advanced`.

### After (Engineered Prompt)
```text
Role: Senior Data Engineer specializing in PostgreSQL analytics queries.

Context:
We store student vocabulary progress in a table with this exact DDL:
CREATE TABLE vocabulary_words (
    id SERIAL PRIMARY KEY,
    word VARCHAR(100) NOT NULL,
    part_of_speech VARCHAR(30) NOT NULL,
    meaning TEXT NOT NULL,
    level VARCHAR(20) NOT NULL,       -- Values: 'Basic', 'Intermediate', 'Advanced'
    learned VARCHAR(3) NOT NULL       -- Values: 'Yes', 'No'
);

Constraints:
1. Compute total_words, learned_count, unlearned_count, and completion_pct (rounded to 1 decimal place) per level.
2. Guard against division by zero using NULLIF(..., 0) and cast to NUMERIC before division.
3. Handle case/whitespace variations on `learned` using LOWER(TRIM(learned)) = 'yes'.
4. Sort output explicitly in logical difficulty order: Basic, Intermediate, Advanced.

Few-Shot Expected Row Example:
| level        | total_words | learned_count | unlearned_count | completion_pct |
|--------------|-------------|---------------|-----------------|----------------|
| Basic        | 36          | 15            | 21              | 41.7           |

Output Format:
Return ONLY a single executable PostgreSQL SELECT statement inside a ```sql code block, with zero introductory prose.
```

### Evaluation Score & Rubric Breakdown (`4.0 / 10 -> 9.5 / 10`)
- **Clarity (1.5/3 -> 3.0/3):** Providing the exact DDL removed all guesswork about column names and `'Yes'`/`'No'` string values.
- **Accuracy (1.5/4 -> 3.5/4):** Requiring `NUMERIC` casting, `NULLIF`, and explicit level sorting prevented integer-truncation bugs and empty-table crashes.
- **Formatting (1.0/3 -> 3.0/3):** Enforcing a single ```sql block eliminated conversational filler so the query runs directly.

---

## 2. Python Pandas Data Validation — CSV Ingestion Pipeline

### Context / Use Case
Building the CSV upload validator (`load_and_validate_csv`) for `app.py` so malformed student uploads (`empty.csv`, missing columns, extra columns, or `NaN` meanings) fail gracefully with clear messages instead of throwing uncaught `KeyError` or `EmptyDataError` exceptions.

### Before (Initial Weak Prompt)
```text
Write a Python function using pandas to load word_list.csv and check if it is valid.
```

### Actual Weak Output / Failure Mode
- Used bare `pd.read_csv(file)` without catching `pd.errors.EmptyDataError` or parser errors.
- Checked only `if df.empty:` without enforcing the exact 5 required columns (`word`, `part_of_speech`, `meaning`, `level`, `learned`) or stripping column whitespace.
- Left `NaN` values in `meaning` and `learned`, causing downstream string `.lower()` calls and Groq prompts to fail with `AttributeError: 'float' object has no attribute 'lower'`.

### After (Engineered Prompt)
```text
Role: Senior Python & Pandas Backend Engineer building defensive data pipelines for Streamlit.

Context:
Users upload a vocabulary CSV into a Streamlit app. Valid files must contain the exact 5 columns (case-insensitive after stripping whitespace):
word, part_of_speech, meaning, level, learned.

Constraints:
1. Write a single Python function `load_and_validate_csv(source)` with type hints returning `tuple[pd.DataFrame | None, str | None]`.
2. Catch `pd.errors.EmptyDataError` and general read exceptions, returning `(None, "<clear user-facing error>")`.
3. Enforce BOTH missing-column and unexpected-column checks against `["word", "part_of_speech", "meaning", "level", "learned"]`.
4. Fill NaN values with "", strip whitespace on all cells, drop rows where `word` or `meaning` is empty, and normalize `learned` to "Yes" or "No".
5. Never print to stdout or call `st.error` inside the function—return the error string cleanly so the UI layer renders it.

Few-Shot Behavior Examples:
- Input: "" -> Output: (None, "The uploaded CSV file is empty...")
- Input: "word,meaning\nbank,river edge\n" -> Output: (None, "Missing required column(s): part_of_speech, level, learned...")

Output Format:
Return ONLY clean, PEP 8 compliant Python code with a concise docstring.
```

### Evaluation Score & Rubric Breakdown (`3.5 / 10 -> 9.5 / 10`)
- **Clarity (1.5/3 -> 3.0/3):** Separating data validation from Streamlit UI (`tuple[DataFrame | None, str | None]`) produced cleanly testable code.
- **Accuracy (1.0/4 -> 3.5/4):** Explicit `NaN` handling, whitespace normalization, and strict 5-column checks eliminated runtime `AttributeError` and schema leaks.
- **Formatting (1.0/3 -> 3.0/3):** Type annotations and pure-function return contract matched `app.py` architecture immediately.

---

## 3. JSON Schema Extraction for Flashcards — Polysemy & Spelling Guardrail

### Context / Use Case
Calling Groq (`openai/gpt-oss-20b`) for a single flashcard row to generate 2 example sentences, synonyms/antonyms JSON, and a `meaning_used` self-audit string without drifting to alternate dictionary senses on words like `bank` or `crane` or breaking JSON on misspelled words like `accomodate`.

### Before (Initial Weak Prompt)
```text
Give me 2 example sentences, synonyms, and antonyms in JSON for the word "bank" (meaning: the sloping land alongside a river or stream).
```

### Actual Weak Output / Failure Mode
- On `bank` and `crane`, the LLM intermittently generated sentences about *depositing cash* or *construction cranes* because financial/machinery senses dominate pretraining corpora.
- Wrapped JSON inside ```` ```json ```` fences or prepended explanatory text.
- When tested with misspelled `"accomodate"`, the model returned an apologetic prose message instead of JSON, crashing `json.loads()`.

### After (Engineered Prompt)
```text
System:
You are a precise lexicographer and verbal aptitude tutor.
Follow these strict rules:
1. Use ONLY the exact dictionary meaning provided by the user. Never switch to an alternate meaning of a polysemous word (e.g., if 'bank' means 'land alongside a river', do NOT write sentences about money or finance; if 'crane' means 'wading bird', do NOT write about construction machinery).
2. Write 2 safe, educational, non-offensive example sentences suitable for aptitude and verbal test preparation.
3. If the word appears misspelt (e.g., 'accomodate') or nonsensical for the given meaning, do NOT break JSON formatting: set "is_misspelt": true, provide "suggested_spelling", and still return valid JSON with helpful sentences.
4. Return ONLY valid JSON with no markdown fences or extra commentary.

Few-Shot Example (Polysemous Word):
Input -> word: "bank", part_of_speech: "Noun", csv_meaning: "the sloping land alongside a river or stream", level: "Basic"
Output ->
{
  "word": "bank",
  "is_misspelt": false,
  "suggested_spelling": "",
  "meaning_used": "sloping land alongside a river or stream",
  "meaning_matches_csv": true,
  "example_sentences": [
    "Wildflowers grew thick along the muddy bank of the river.",
    "The hikers rested on the grassy bank while watching the stream."
  ],
  "synonyms": ["riverbank", "shore", "embankment"],
  "antonyms": ["midstream", "channel"]
}

User:
Generate a flashcard study pack for ONE vocabulary row:
- word: {word}
- part_of_speech: {part_of_speech}
- csv_meaning: {meaning}
- level: {level}
Return strict JSON matching the exact schema above.
```

### Evaluation Score & Rubric Breakdown (`4.0 / 10 -> 9.5 / 10`)
- **Clarity (1.5/3 -> 3.0/3):** Explicit negative constraints (`do NOT write about money or finance`) paired with a polysemous few-shot example removed ambiguity.
- **Accuracy (1.5/4 -> 3.5/4):** Requiring `meaning_used` and `is_misspelt` allowed Python to catch sense drift and surface spelling notices safely.
- **Formatting (1.0/3 -> 3.0/3):** Strict raw-JSON instructions produced clean, schema-compliant objects across standard, polysemous, and misspelled inputs.

---

## 4. Technical Bug Diagnosis — Semantic Overlap & MCQ Pre-Selection

### Context / Use Case
Diagnosing two subtle bugs caught during QA of `mini_project/app.py`: (a) `verify_meaning_consistency()` falsely approving drifted meanings for `crane`, and (b) `st.radio` silently pre-selecting Option A as the correct answer on every newly generated quiz.

### Before (Initial Weak Prompt)
```text
My flashcard meaning checker and quiz radio buttons are acting weird. Fix my Python code.
```

### Actual Weak Output / Failure Mode
- Without seeing the exact code or failing inputs, the LLM suggested generic advice ("try using regex" or "check Streamlit session state") that failed to spot the root causes (`tall`/`long` token overlap and `st.radio`'s default `index=0`).

### After (Engineered Prompt)
```text
Role: Staff Python Debugging Engineer specializing in NLP heuristics and Streamlit state lifecycles.

Context & Observed Failures:
1. Meaning Drift Bug: `verify_meaning_consistency("a large tall wading bird with long legs and a long neck", "a tall machine with a long arm for lifting heavy objects")` returned `True` (false match) because my checker only rejected when `overlap == 0 and jaccard < 0.12`.
2. Quiz Bias Bug: In Streamlit, `st.radio("Choose answer", options=q["options"])` pre-selects the first option immediately on render, and the LLM often puts `answer` at index 0.

Code Snippet:
<paste exact `verify_meaning_consistency` and `st.radio` block>

Constraints:
1. Explain the exact root cause of both bugs before writing any code.
2. Fix Bug 1 without adding heavy ML dependencies (keep pure Python token comparison).
3. Fix Bug 2 so NO option is pre-selected (`index=None`), options shuffle once on generation without reshuffling on click, and keys reset cleanly across quiz regenerations.
4. Provide a minimal `assert`-based regression test proving both bugs are resolved.

Output Format:
Use 3 headings: `Root Cause`, `Minimal Code Patch`, and `Regression Test`.
```

### Evaluation Score & Rubric Breakdown (`4.5 / 10 -> 9.5 / 10`)
- **Clarity (1.5/3 -> 3.0/3):** Providing the exact failing strings (`crane` bird vs. machine) and UI symptom pinpointed the bug immediately.
- **Accuracy (2.0/4 -> 3.5/4):** Constraining to pure Python prevented bloated dependency suggestions and produced the exact `STOPWORDS` + `jaccard >= 0.15` + `index=None` fix.
- **Formatting (1.0/3 -> 3.0/3):** Structured 3-heading output gave a verifiable patch plus an executable regression test.

---

## 5. Study Quiz Generation — Shuffled Fill-in-the-Blank MCQs

### Context / Use Case
Generating fair, context-rich fill-in-the-blank MCQs strictly from the 2–6 unlearned vocabulary words selected by the student in the Revision Quiz tab—never inventing outside words or revealing the answer via mismatched parts of speech.

### Before (Initial Weak Prompt)
```text
Create a 4-question multiple choice quiz for these words: abundant, adapt, bank, crane.
```

### Actual Weak Output / Failure Mode
- Returned plain-text numbered questions (`A) ... B) ...`) instead of JSON.
- Used `bank` in the financial sense rather than the CSV riverbank sense.
- Mixed nouns and verbs in the options (`A) adapt [Verb]`, `B) bank [Noun]`), letting students guess purely by grammar rather than vocabulary knowledge.

### After (Engineered Prompt)
```text
System:
You are an aptitude and verbal ability MCQ quiz generator.
Follow these strict rules:
1. Create exactly one fill-in-the-blank multiple-choice question for each selected word provided by the user.
2. Each sentence MUST use the word strictly according to its provided csv_meaning.
3. Replace the target word in the sentence with exactly six underscores: ______
4. Provide 4 options per question: the exact target word plus 3 plausible distractors of the SAME part of speech.
5. Keep all sentences respectful, clear, and non-offensive.
6. Return ONLY valid JSON with no markdown fences or extra text.

Few-Shot Example:
Input Row -> {"word": "bank", "part_of_speech": "Noun", "meaning": "the sloping land alongside a river or stream"}
Output Item ->
{
  "word": "bank",
  "sentence_with_blank": "After rowing across the river, they pulled the canoe onto the muddy ______.",
  "options": ["bank", "cliff", "valley", "meadow"],
  "answer": "bank",
  "explanation": "In this context, 'bank' refers to the sloping land alongside a river or stream."
}

User:
Create a fill-in-the-blank MCQ quiz using ONLY these selected words:
{selected_words_json}

Return strict JSON with top-level key `"questions"` matching the schema above.
```

### Evaluation Score & Rubric Breakdown (`3.5 / 10 -> 9.0 / 10`)
- **Clarity (1.0/3 -> 2.5/3):** Requiring exact six-underscore blanks (`______`) and same-POS distractors dramatically improved question quality.
- **Accuracy (1.5/4 -> 3.5/4):** Passing `part_of_speech` and `meaning` per row prevented financial-sense drift on `bank` and eliminated cross-POS giveaways.
- **Formatting (1.0/3 -> 3.0/3):** Strict JSON schema integrated directly with Python's `validate_quiz_items()` and `random.shuffle()`.
