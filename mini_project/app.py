"""AI-31: Vocabulary Flashcard Builder — Glassmorphic Streamlit + Groq + Pandas App."""

from __future__ import annotations

import html
import json
import os
import random
import re
from typing import Any

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL_NAME = "openai/gpt-oss-20b"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV_PATH = os.path.join(BASE_DIR, "data", "word_list.csv")
REQUIRED_COLUMNS = ["word", "part_of_speech", "meaning", "level", "learned"]
VALID_LEVELS = ["Basic", "Intermediate", "Advanced"]
STOPWORDS = {
    "a", "an", "the", "to", "of", "in", "on", "or", "and", "for", "with", "by",
    "from", "that", "this", "is", "are", "be", "as", "at", "it", "into", "one",
    "ones", "someone", "something", "being", "having", "showing", "used", "make",
    "made", "more", "very", "not", "without", "which", "who", "whom", "whose",
    "tall", "long", "short", "large", "small", "big", "little", "heavy", "light",
    "object", "objects", "thing", "things", "person", "state", "quality", "action",
}

FLASHCARD_SYSTEM_PROMPT = (
    "You are a precise lexicographer and verbal aptitude tutor.\n"
    "Follow these strict rules:\n"
    "1. Use ONLY the exact dictionary meaning provided by the user. Never switch to an "
    "alternate meaning of a polysemous word (e.g., if 'bank' means 'land alongside a river', "
    "do NOT write sentences about money or finance; if 'crane' means 'wading bird', do NOT write about construction machinery).\n"
    "2. Write 2 safe, educational, non-offensive example sentences suitable for aptitude and "
    "verbal test preparation.\n"
    "3. If the word appears misspelt (e.g., 'accomodate') or nonsensical for the given meaning, "
    "do NOT break JSON formatting: set \"is_misspelt\": true, provide \"suggested_spelling\", "
    "and still return valid JSON with helpful sentences.\n"
    "4. Return ONLY valid JSON with no markdown fences or extra commentary."
)

QUIZ_SYSTEM_PROMPT = (
    "You are an aptitude and verbal ability MCQ quiz generator.\n"
    "Follow these strict rules:\n"
    "1. Create exactly one fill-in-the-blank multiple-choice question for each selected word provided by the user.\n"
    "2. Each sentence MUST use the word strictly according to its provided csv_meaning.\n"
    "3. Replace the target word in the sentence with exactly six underscores: ______\n"
    "4. Provide 4 options per question: the exact target word plus 3 plausible distractors of the same part of speech.\n"
    "5. Keep all sentences respectful, clear, and non-offensive.\n"
    "6. Return ONLY valid JSON with no markdown fences or extra text."
)


# ---------------------------------------------------------------------------
# Glassmorphic Theme Styling
# ---------------------------------------------------------------------------
def inject_glass_theme() -> None:
    """Inject modern glassmorphism CSS for cards, sidebar, badges, and buttons."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 12% 18%, rgba(56, 189, 248, 0.18) 0%, transparent 38%),
                radial-gradient(circle at 86% 14%, rgba(168, 85, 247, 0.20) 0%, transparent 40%),
                radial-gradient(circle at 72% 82%, rgba(16, 185, 129, 0.14) 0%, transparent 42%),
                linear-gradient(135deg, #070b19 0%, #0f172a 50%, #131c36 100%);
            color: #f1f5f9;
        }

        [data-testid="stHeader"] {
            background: rgba(7, 11, 25, 0.35);
            backdrop-filter: blur(12px);
        }

        [data-testid="stSidebar"] {
            background: rgba(15, 23, 42, 0.62);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border-right: 1px solid rgba(255, 255, 255, 0.10);
            color: #f1f5f9;
        }

        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stTabs"] button,
        [data-testid="stRadio"] label p {
            color: #e2e8f0 !important;
        }

        .glass-hero {
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.10), rgba(255, 255, 255, 0.04));
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border: 1px solid rgba(255, 255, 255, 0.16);
            border-radius: 22px;
            padding: 1.5rem 1.8rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 12px 40px rgba(0, 0, 0, 0.32);
        }

        .hero-kicker {
            display: inline-block;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: #7dd3fc;
            background: rgba(56, 189, 248, 0.14);
            border: 1px solid rgba(56, 189, 248, 0.30);
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            margin-bottom: 0.6rem;
        }

        .hero-title {
            font-size: 2rem;
            font-weight: 800;
            margin: 0;
            background: linear-gradient(90deg, #ffffff 0%, #bae6fd 55%, #ddd6fe 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero-subtitle {
            color: #cbd5e1;
            font-size: 0.96rem;
            margin-top: 0.35rem;
            margin-bottom: 0;
        }

        .glass-metric {
            background: rgba(255, 255, 255, 0.06);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 18px;
            padding: 0.95rem 1.05rem;
            min-height: 96px;
            box-shadow: 0 8px 28px rgba(0, 0, 0, 0.22);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }

        .glass-metric:hover {
            transform: translateY(-2px);
            border-color: rgba(125, 211, 252, 0.40);
        }

        .metric-label {
            font-size: 0.68rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #94a3b8;
            font-weight: 600;
            white-space: nowrap;
        }

        .metric-value {
            font-size: 1.42rem;
            font-weight: 800;
            color: #f8fafc;
            margin-top: 0.25rem;
            white-space: nowrap;
        }

        .flashcard-front, .flashcard-back {
            backdrop-filter: blur(22px);
            -webkit-backdrop-filter: blur(22px);
            border-radius: 26px;
            padding: 2.2rem 2.2rem;
            min-height: 290px;
            margin: 0.75rem 0 1.1rem 0;
            box-shadow: 0 18px 48px rgba(2, 6, 23, 0.45);
            animation: cardReveal 0.28s ease-out;
        }

        .flashcard-front {
            background: linear-gradient(145deg, rgba(56, 189, 248, 0.12), rgba(168, 85, 247, 0.10), rgba(255, 255, 255, 0.04));
            border: 1px solid rgba(125, 211, 252, 0.30);
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            text-align: center;
        }

        .flashcard-back {
            background: linear-gradient(145deg, rgba(16, 185, 129, 0.10), rgba(59, 130, 246, 0.09), rgba(255, 255, 255, 0.05));
            border: 1px solid rgba(110, 231, 183, 0.30);
        }

        @keyframes cardReveal {
            from { opacity: 0; transform: translateY(6px) scale(0.99); }
            to { opacity: 1; transform: translateY(0) scale(1); }
        }

        .card-word {
            font-size: 2.8rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #ffffff;
            margin: 0.65rem 0 0.45rem 0;
        }

        .card-word-sm {
            font-size: 1.9rem;
            font-weight: 800;
            color: #ffffff;
            margin: 0 0 0.35rem 0;
        }

        .pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            align-items: center;
        }

        .glass-pill {
            display: inline-block;
            padding: 0.26rem 0.72rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            border: 1px solid rgba(255, 255, 255, 0.20);
            background: rgba(255, 255, 255, 0.09);
            color: #e2e8f0;
        }

        .pill-basic { background: rgba(16, 185, 129, 0.18); border-color: rgba(52, 211, 153, 0.45); color: #a7f3d0; }
        .pill-inter { background: rgba(56, 189, 248, 0.18); border-color: rgba(56, 189, 248, 0.45); color: #bae6fd; }
        .pill-adv { background: rgba(168, 85, 247, 0.20); border-color: rgba(192, 132, 252, 0.45); color: #e9d5ff; }
        .pill-learned { background: rgba(34, 197, 94, 0.20); border-color: rgba(74, 222, 128, 0.45); color: #bbf7d0; }
        .pill-unlearned { background: rgba(245, 158, 11, 0.18); border-color: rgba(251, 191, 36, 0.45); color: #fde68a; }
        .pill-verified { background: rgba(16, 185, 129, 0.22); border-color: rgba(52, 211, 153, 0.55); color: #a7f3d0; }
        .pill-mismatch { background: rgba(239, 68, 68, 0.22); border-color: rgba(248, 113, 113, 0.55); color: #fecaca; }
        .pill-syn { background: rgba(56, 189, 248, 0.16); border-color: rgba(56, 189, 248, 0.35); color: #bae6fd; }
        .pill-ant { background: rgba(244, 114, 182, 0.16); border-color: rgba(244, 114, 182, 0.35); color: #fbcfe8; }

        .meaning-box {
            background: rgba(255, 255, 255, 0.06);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 14px;
            padding: 0.9rem 1.1rem;
            margin: 0.85rem 0;
        }

        .sentence-item {
            background: rgba(15, 23, 42, 0.45);
            border-left: 3px solid #38bdf8;
            border-radius: 10px;
            padding: 0.7rem 0.95rem;
            margin-bottom: 0.55rem;
            color: #e2e8f0;
            font-size: 0.95rem;
        }

        .quiz-card {
            background: rgba(255, 255, 255, 0.06);
            backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 18px;
            padding: 1.1rem 1.3rem;
            margin-bottom: 0.75rem;
        }

        .responsible-footer {
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 14px;
            padding: 0.85rem 1.1rem;
            margin-top: 1.8rem;
            font-size: 0.84rem;
            color: #94a3b8;
        }

        div.stButton > button, div.stDownloadButton > button {
            background: rgba(255, 255, 255, 0.08);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.18);
            border-radius: 12px;
            color: #f8fafc;
            font-weight: 600;
            transition: all 0.18s ease;
        }

        div.stButton > button:hover, div.stDownloadButton > button:hover {
            background: rgba(56, 189, 248, 0.22);
            border-color: rgba(125, 211, 252, 0.55);
            transform: translateY(-1px);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Pure Pandas Data & Validation Helpers
# ---------------------------------------------------------------------------
def load_and_validate_csv(source: Any) -> tuple[pd.DataFrame | None, str | None]:
    """Read a CSV file or buffer and validate required columns and non-empty rows."""
    try:
        df = pd.read_csv(source)
    except pd.errors.EmptyDataError:
        return None, "The uploaded CSV file is empty. Please provide a valid word_list.csv file."
    except Exception as exc:
        return None, f"Could not parse CSV file: {exc}"

    if df is None or df.empty:
        return None, "The CSV contains zero rows. Minimum required dataset has vocabulary rows."

    df.columns = [str(col).strip().lower() for col in df.columns]
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    extra_cols = [col for col in df.columns if col not in REQUIRED_COLUMNS]
    if missing_cols or extra_cols:
        parts = []
        if missing_cols:
            parts.append(f"Missing required column(s): {', '.join(missing_cols)}")
        if extra_cols:
            parts.append(f"Unexpected column(s): {', '.join(extra_cols)}")
        return (
            None,
            f"{'; '.join(parts)}. Expected exact 5 columns: {', '.join(REQUIRED_COLUMNS)}.",
        )

    df = df[REQUIRED_COLUMNS].copy()
    for col in REQUIRED_COLUMNS:
        df[col] = df[col].fillna("").astype(str).str.strip()

    # Drop rows missing essential word or meaning
    df = df[(df["word"] != "") & (df["meaning"] != "")].reset_index(drop=True)
    if df.empty:
        return None, "No valid rows found after removing blank 'word' or 'meaning' entries."

    df["learned"] = df["learned"].apply(
        lambda val: "Yes" if val.lower() in {"yes", "y", "true", "1"} else "No"
    )
    df["level"] = df["level"].apply(
        lambda val: val.title() if val.title() in VALID_LEVELS else (val or "Intermediate")
    )
    return df, None


def compute_progress_stats(df: pd.DataFrame) -> dict[str, Any]:
    """Compute all totals, averages, and level breakdowns strictly using pandas."""
    total_words = int(len(df))
    learned_count = int((df["learned"] == "Yes").sum())
    unlearned_count = int((df["learned"] == "No").sum())
    mastery_pct = round((learned_count / total_words) * 100, 1) if total_words > 0 else 0.0

    level_summary = (
        df.assign(is_learned=(df["learned"] == "Yes").astype(int))
        .groupby("level", as_index=False)
        .agg(
            Total=("word", "count"),
            Learned=("is_learned", "sum"),
        )
    )
    level_summary["Unlearned"] = level_summary["Total"] - level_summary["Learned"]
    level_summary["Mastery %"] = (
        (level_summary["Learned"] / level_summary["Total"]) * 100
    ).round(1)

    return {
        "total": total_words,
        "learned": learned_count,
        "unlearned": unlearned_count,
        "mastery_pct": mastery_pct,
        "level_summary": level_summary,
    }


def filter_words(df: pd.DataFrame, level_choice: str, unlearned_only: bool) -> pd.DataFrame:
    """Filter vocabulary DataFrame by level and learned status using pandas."""
    filtered = df.copy()
    if level_choice != "All":
        filtered = filtered[filtered["level"] == level_choice]
    if unlearned_only:
        filtered = filtered[filtered["learned"] == "No"]
    return filtered


# ---------------------------------------------------------------------------
# Groq API & Meaning Consistency Helpers
# ---------------------------------------------------------------------------
def resolve_groq_api_key() -> str:
    """Safely read GROQ_API_KEY from st.secrets or .env / environment variables."""
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
        if secret_key:
            return str(secret_key).strip()
    except Exception:
        pass

    return os.getenv("GROQ_API_KEY", "").strip()


def extract_json_payload(raw_text: str) -> dict[str, Any]:
    """Extract and parse JSON safely from LLM text output."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise


def tokenize_meaning(text: str) -> set[str]:
    """Normalize a definition string into content tokens for mismatch comparison."""
    words = re.findall(r"[a-z]{3,}", text.lower())
    return {w[:5] for w in words if w not in STOPWORDS}


def verify_meaning_consistency(
    csv_meaning: str, ai_meaning_used: str, ai_self_flag: bool = True
) -> tuple[bool, str]:
    """Compare AI's returned meaning_used against CSV meaning and flag mismatches."""
    if not ai_meaning_used.strip():
        return False, "AI did not return 'meaning_used' for verification."

    csv_tokens = tokenize_meaning(csv_meaning)
    ai_tokens = tokenize_meaning(ai_meaning_used)

    if not csv_tokens or not ai_tokens:
        return bool(ai_self_flag), "Verified via model self-check."

    overlap = len(csv_tokens & ai_tokens)
    union = len(csv_tokens | ai_tokens)
    jaccard = overlap / union if union else 0.0

    # Require explicit positive match and meaningful core-token overlap
    if not ai_self_flag or overlap == 0 or jaccard < 0.15:
        return (
            False,
            f"Meaning drift detected (CSV: '{csv_meaning}' vs AI: '{ai_meaning_used}').",
        )
    return True, "AI meaning aligns with the CSV dictionary meaning."


def call_groq_json(api_key: str, system_prompt: str, user_prompt: str) -> tuple[dict[str, Any] | None, str | None]:
    """Call Groq API using openai/gpt-oss-20b and return parsed JSON or clear error."""
    if not api_key:
        return None, "Missing GROQ_API_KEY. Set it in .streamlit/secrets.toml or .env."

    try:
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.2,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content or ""
        if not content.strip():
            return None, "Groq API returned an empty response. Please try again."

        parsed = extract_json_payload(content)
        if not isinstance(parsed, dict):
            return None, "AI returned invalid JSON structure (expected JSON object)."
        return parsed, None
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON returned by AI: {exc}"
    except Exception as exc:
        return None, f"Groq API request failed: {exc}"


def generate_flashcard_study_pack(api_key: str, row: pd.Series) -> tuple[dict[str, Any] | None, str | None]:
    """Generate 2 meaning-consistent sentences, meaning check, and JSON synonyms/antonyms for 1 row."""
    user_prompt = (
        "Generate a flashcard study pack for ONE vocabulary row:\n"
        f"- word: {row['word']}\n"
        f"- part_of_speech: {row['part_of_speech']}\n"
        f"- csv_meaning: {row['meaning']}\n"
        f"- level: {row['level']}\n\n"
        "Return strict JSON with this exact schema:\n"
        "{\n"
        '  "word": "<exact input word>",\n'
        '  "is_misspelt": false,\n'
        '  "suggested_spelling": "",\n'
        '  "meaning_used": "<concise definition of the exact sense used in your example sentences>",\n'
        '  "meaning_matches_csv": true,\n'
        '  "example_sentences": [\n'
        '    "<sentence 1 using the word strictly in csv_meaning>",\n'
        '    "<sentence 2 using the word strictly in csv_meaning>"\n'
        "  ],\n"
        '  "synonyms": ["<syn1>", "<syn2>", "<syn3>"],\n'
        '  "antonyms": ["<ant1>", "<ant2>"]\n'
        "}"
    )
    data, err = call_groq_json(api_key, FLASHCARD_SYSTEM_PROMPT, user_prompt)
    if err or data is None:
        return None, err

    sentences = data.get("example_sentences", [])
    if not isinstance(sentences, list) or len(sentences) == 0:
        return None, "AI output was missing 'example_sentences'. Please regenerate."

    synonyms = data.get("synonyms", [])
    antonyms = data.get("antonyms", [])
    meaning_used = str(data.get("meaning_used", "")).strip()
    ai_self_flag = bool(data.get("meaning_matches_csv", True))
    is_consistent, consistency_note = verify_meaning_consistency(
        str(row["meaning"]), meaning_used, ai_self_flag
    )

    return {
        "word": str(data.get("word", row["word"])),
        "is_misspelt": bool(data.get("is_misspelt", False)),
        "suggested_spelling": str(data.get("suggested_spelling", "")).strip(),
        "meaning_used": meaning_used,
        "is_consistent": is_consistent,
        "consistency_note": consistency_note,
        "example_sentences": [str(s).strip() for s in sentences[:2]],
        "synonyms_antonyms_json": {
            "synonyms": [str(x).strip() for x in synonyms] if isinstance(synonyms, list) else [],
            "antonyms": [str(x).strip() for x in antonyms] if isinstance(antonyms, list) else [],
        },
    }, None


def validate_quiz_items(
    raw_questions: Any,
    allowed_words: set[str],
    word_meta: dict[str, dict[str, str]] | None = None,
) -> list[dict[str, Any]]:
    """Verify every MCQ item references a real selected word and shuffles its 4 options once."""
    if not isinstance(raw_questions, list):
        return []

    allowed_lookup = {w.lower(): w for w in allowed_words}
    valid_items: list[dict[str, Any]] = []
    seen_words: set[str] = set()

    for item in raw_questions:
        if not isinstance(item, dict):
            continue
        word_raw = str(item.get("word", "")).strip()
        answer_raw = str(item.get("answer", word_raw)).strip()
        sentence = str(item.get("sentence_with_blank", "")).strip()
        options = item.get("options", [])
        explanation = str(item.get("explanation", "")).strip()

        canonical = allowed_lookup.get(word_raw.lower())
        if not canonical or canonical.lower() in seen_words:
            continue
        if "______" not in sentence or not isinstance(options, list):
            continue

        answer_canonical = canonical if answer_raw.lower() == canonical.lower() else answer_raw
        clean_options: list[str] = []
        seen_opts: set[str] = set()
        for opt in options:
            opt_s = str(opt).strip()
            if opt_s and opt_s.lower() not in seen_opts:
                seen_opts.add(opt_s.lower())
                clean_options.append(opt_s)

        if answer_canonical.lower() not in seen_opts:
            clean_options.insert(0, answer_canonical)
            seen_opts.add(answer_canonical.lower())

        clean_options = clean_options[:4]
        if answer_canonical not in clean_options:
            clean_options[-1] = answer_canonical

        if len(clean_options) < 2:
            continue

        # Shuffle options once so the correct answer is never fixed as Option A
        random.shuffle(clean_options)

        meta = (word_meta or {}).get(canonical.lower(), {})
        seen_words.add(canonical.lower())
        valid_items.append(
            {
                "word": canonical,
                "sentence_with_blank": sentence,
                "options": clean_options,
                "answer": answer_canonical,
                "part_of_speech": meta.get("part_of_speech", ""),
                "explanation": explanation,
            }
        )
    return valid_items


def generate_quiz_questions(api_key: str, selected_df: pd.DataFrame) -> tuple[list[dict[str, Any]] | None, str | None]:
    """Shuffle selected rows and send ONLY those rows/columns to Groq for an MCQ fill-in-the-blank quiz."""
    shuffled_df = selected_df.sample(frac=1).reset_index(drop=True)
    payload_rows = shuffled_df[["word", "part_of_speech", "meaning"]].to_dict(orient="records")
    user_prompt = (
        "Create a fill-in-the-blank MCQ quiz using ONLY these selected words:\n"
        f"{json.dumps(payload_rows, indent=2)}\n\n"
        "Return strict JSON with this exact schema:\n"
        "{\n"
        '  "questions": [\n'
        "    {\n"
        '      "word": "<exact word from input list>",\n'
        '      "sentence_with_blank": "<sentence containing ______>",\n'
        '      "options": ["<opt1>", "<opt2>", "<opt3>", "<opt4>"],\n'
        '      "answer": "<exact word from input list>",\n'
        '      "explanation": "<short 1-sentence explanation matching csv_meaning>"\n'
        "    }\n"
        "  ]\n"
        "}"
    )
    data, err = call_groq_json(api_key, QUIZ_SYSTEM_PROMPT, user_prompt)
    if err or data is None:
        return None, err

    allowed_words = set(shuffled_df["word"].tolist())
    word_meta = {
        str(r["word"]).strip().lower(): {
            "part_of_speech": str(r["part_of_speech"]).strip(),
            "meaning": str(r["meaning"]).strip(),
        }
        for _, r in shuffled_df.iterrows()
    }
    valid_items = validate_quiz_items(data.get("questions", []), allowed_words, word_meta)
    if not valid_items:
        return None, "AI failed to produce valid MCQ quiz items matching your selected words. Please retry."
    random.shuffle(valid_items)
    return valid_items, None


# ---------------------------------------------------------------------------
# UI Rendering Helpers
# ---------------------------------------------------------------------------
def level_pill_class(level: str) -> str:
    return {
        "Basic": "pill-basic",
        "Intermediate": "pill-inter",
        "Advanced": "pill-adv",
    }.get(level, "pill-inter")


def render_flashcard(row: pd.Series, ai_pack: dict[str, Any] | None, is_flipped: bool) -> None:
    """Render the glassmorphic front or back face of the current flashcard."""
    word_esc = html.escape(str(row["word"]))
    pos_esc = html.escape(str(row["part_of_speech"]))
    level_str = str(row["level"])
    level_esc = html.escape(level_str)
    meaning_esc = html.escape(str(row["meaning"]))
    learned_str = str(row["learned"])
    learned_class = "pill-learned" if learned_str == "Yes" else "pill-unlearned"
    learned_label = "Learned ✓" if learned_str == "Yes" else "Unlearned"

    if not is_flipped:
        st.markdown(
            f"""
            <div class="flashcard-front">
                <div class="pill-row" style="justify-content:center;">
                    <span class="glass-pill">{pos_esc}</span>
                    <span class="glass-pill {level_pill_class(level_str)}">{level_esc}</span>
                    <span class="glass-pill {learned_class}">{learned_label}</span>
                </div>
                <div class="card-word">{word_esc}</div>
                <p style="color:#cbd5e1; font-size:0.95rem; margin-top:0.4rem;">
                    Click <strong>Flip Card</strong> below to reveal the dictionary meaning, AI sentences &amp; JSON synonyms.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # Back face
    ai_html = ""
    if ai_pack:
        if ai_pack.get("is_misspelt"):
            sugg = html.escape(ai_pack.get("suggested_spelling", "") or "Check spelling")
            ai_html += (
                f'<div class="meaning-box" style="border-color:rgba(251,191,36,0.55);">'
                f'<strong style="color:#fde68a;">Spelling Notice:</strong> '
                f'This word may be misspelt. Suggested: <strong>{sugg}</strong></div>'
            )

        badge_cls = "pill-verified" if ai_pack["is_consistent"] else "pill-mismatch"
        badge_txt = "✅ Verified Match" if ai_pack["is_consistent"] else "⚠️ Meaning Mismatch"
        meaning_used_esc = html.escape(ai_pack["meaning_used"])
        note_esc = html.escape(ai_pack["consistency_note"])

        sentences_html = "".join(
            f'<div class="sentence-item"><strong>Example Sentence {idx}:</strong> {html.escape(sent)}</div>'
            for idx, sent in enumerate(ai_pack["example_sentences"], start=1)
        )

        syns = ai_pack["synonyms_antonyms_json"].get("synonyms", [])
        ants = ai_pack["synonyms_antonyms_json"].get("antonyms", [])
        syn_pills = "".join(f'<span class="glass-pill pill-syn">{html.escape(s)}</span>' for s in syns) or '<span class="glass-pill">None</span>'
        ant_pills = "".join(f'<span class="glass-pill pill-ant">{html.escape(a)}</span>' for a in ants) or '<span class="glass-pill">None</span>'

        ai_html += f"""
        <div style="margin-top:0.85rem;">
            <div class="pill-row" style="margin-bottom:0.55rem;">
                <span class="glass-pill {badge_cls}">{badge_txt}</span>
                <span style="font-size:0.84rem; color:#cbd5e1;">{note_esc}</span>
            </div>
            <div style="font-size:0.85rem; color:#94a3b8; margin-bottom:0.75rem;">
                <strong>Meaning Used:</strong> {meaning_used_esc}
            </div>
            <div style="font-size:0.82rem; text-transform:uppercase; letter-spacing:0.08em; color:#7dd3fc; font-weight:700; margin-bottom:0.4rem;">
                AI Example Sentences (Meaning-Consistent)
            </div>
            {sentences_html}
            <div style="margin-top:0.75rem;">
                <span style="font-size:0.80rem; color:#94a3b8; font-weight:600; margin-right:0.4rem;">Synonyms:</span>
                {syn_pills}
            </div>
            <div style="margin-top:0.45rem;">
                <span style="font-size:0.80rem; color:#94a3b8; font-weight:600; margin-right:0.4rem;">Antonyms:</span>
                {ant_pills}
            </div>
        </div>
        """
    else:
        ai_html = (
            '<div style="color:#94a3b8; font-size:0.9rem; margin-top:0.75rem;">'
            'Click <strong>Generate AI Study Pack</strong> below to fetch 2 meaning-consistent sentences, '
            'consistency check, and synonyms/antonyms JSON via Groq.'
            "</div>"
        )

    st.markdown(
        f"""
        <div class="flashcard-back">
            <div class="pill-row" style="justify-content:space-between;">
                <div class="pill-row">
                    <span class="glass-pill">{pos_esc}</span>
                    <span class="glass-pill {level_pill_class(level_str)}">{level_esc}</span>
                </div>
                <span class="glass-pill {learned_class}">{learned_label}</span>
            </div>
            <div class="card-word-sm" style="margin-top:0.6rem;">{word_esc}</div>
            <div class="meaning-box">
                <div style="font-size:0.76rem; text-transform:uppercase; letter-spacing:0.08em; color:#6ee7b7; font-weight:700;">
                    CSV Dictionary Meaning
                </div>
                <div style="font-size:1.05rem; color:#f8fafc; margin-top:0.2rem;">{meaning_esc}</div>
            </div>
            {ai_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Main Application
# ---------------------------------------------------------------------------
def main() -> None:
    st.set_page_config(
        page_title="AI-31 Vocabulary Flashcard Builder",
        page_icon="✨",
        layout="wide",
    )
    inject_glass_theme()

    # Initialize session_state keys
    if "df" not in st.session_state:
        st.session_state.df = None
    if "data_source_id" not in st.session_state:
        st.session_state.data_source_id = None
    if "card_idx" not in st.session_state:
        st.session_state.card_idx = 0
    if "is_flipped" not in st.session_state:
        st.session_state.is_flipped = False
    if "ai_cache" not in st.session_state:
        st.session_state.ai_cache = {}
    if "quiz_items" not in st.session_state:
        st.session_state.quiz_items = []
    if "quiz_gen_id" not in st.session_state:
        st.session_state.quiz_gen_id = 0
    if "quiz_submitted" not in st.session_state:
        st.session_state.quiz_submitted = False

    # Hero Header
    st.markdown(
        """
        <div class="glass-hero">
            <div class="hero-kicker">Generative AI · Mini-Project AI-31</div>
            <h1 class="hero-title">Vocabulary Flashcard Builder</h1>
            <p class="hero-subtitle">
                Interactive glassmorphic flashcard studio, meaning-verified Groq AI sentences, JSON synonyms/antonyms, and Pandas-tracked revision quizzes.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Sidebar Controls
    with st.sidebar:
        st.markdown("### 📂 Dataset & Filters")
        use_sample = st.checkbox("Use built-in sample CSV (data/word_list.csv)", value=True)
        uploaded_file = st.file_uploader("Or upload your word_list.csv", type=["csv"])

        source_obj: Any = None
        source_id = ""
        if uploaded_file is not None:
            source_obj = uploaded_file
            source_id = f"upload:{uploaded_file.name}:{uploaded_file.size}"
        elif use_sample and os.path.exists(DEFAULT_CSV_PATH):
            source_obj = DEFAULT_CSV_PATH
            source_id = f"sample:{DEFAULT_CSV_PATH}"

        if source_obj is not None and st.session_state.data_source_id != source_id:
            loaded_df, load_err = load_and_validate_csv(source_obj)
            if load_err:
                st.error(load_err)
                st.session_state.df = None
            else:
                st.session_state.df = loaded_df
                st.session_state.data_source_id = source_id
                st.session_state.card_idx = 0
                st.session_state.is_flipped = False
                st.session_state.ai_cache = {}
                st.session_state.quiz_items = []
                st.session_state.quiz_submitted = False
        elif source_obj is None:
            st.session_state.df = None
            st.session_state.data_source_id = None

        st.markdown("---")
        level_choice = st.selectbox("Filter by Level", ["All", "Basic", "Intermediate", "Advanced"])
        unlearned_only = st.toggle("Show Unlearned Only", value=True)

        api_key = resolve_groq_api_key()
        if not api_key:
            st.error("GROQ_API_KEY is missing. Add it to .env or .streamlit/secrets.toml.")

    df = st.session_state.df
    if df is None:
        st.info("Upload a valid CSV with columns `word, part_of_speech, meaning, level, learned` or enable the built-in sample CSV in the sidebar.")
        st.stop()

    # Pandas Progress Metrics
    stats = compute_progress_stats(df)
    filtered_df = filter_words(df, level_choice, unlearned_only)

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            f'<div class="glass-metric"><div class="metric-label">Total Words</div><div class="metric-value">{stats["total"]}</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="glass-metric"><div class="metric-label">Learned / Unlearned</div><div class="metric-value">{stats["learned"]} / {stats["unlearned"]}</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f'<div class="glass-metric"><div class="metric-label">Completion %</div><div class="metric-value">{stats["mastery_pct"]}%</div></div>',
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f'<div class="glass-metric"><div class="metric-label">Filtered Study Deck</div><div class="metric-value">{len(filtered_df)}</div></div>',
            unsafe_allow_html=True,
        )

    st.progress(min(stats["mastery_pct"] / 100.0, 1.0))

    # Sidebar Level Breakdown & Download Updated CSV
    with st.sidebar:
        st.markdown("---")
        st.markdown("### 📊 Progress Breakdown")
        st.dataframe(stats["level_summary"], width="stretch", hide_index=True)
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Updated CSV",
            data=csv_bytes,
            file_name="word_list_updated.csv",
            mime="text/csv",
            width="stretch",
        )

    tab_cards, tab_quiz, tab_data = st.tabs(
        ["🃏 Flashcard Studio", "📝 Fill-in-the-Blank Quiz", "📊 Dataset & Analytics"]
    )

    # -----------------------------------------------------------------------
    # Tab 1: Flip-Style Flashcards
    # -----------------------------------------------------------------------
    with tab_cards:
        if filtered_df.empty:
            st.warning(
                "No words match your current filter (all words in this level may already be marked as Learned). "
                "Toggle off 'Show Unlearned Only' or switch the level filter."
            )
        else:
            indices = filtered_df.index.tolist()
            if st.session_state.card_idx >= len(indices):
                st.session_state.card_idx = 0

            active_df_idx = indices[st.session_state.card_idx]
            current_row = df.loc[active_df_idx]
            cache_key = f"{active_df_idx}:{current_row['word']}:{current_row['meaning']}"
            ai_pack = st.session_state.ai_cache.get(cache_key)

            st.caption(
                f"Card {st.session_state.card_idx + 1} of {len(indices)} · "
                f"Filter: **{level_choice}** ({'Unlearned Only' if unlearned_only else 'All Statuses'})"
            )
            render_flashcard(current_row, ai_pack, st.session_state.is_flipped)
            if ai_pack and ai_pack.get("is_misspelt"):
                sugg_text = ai_pack.get("suggested_spelling", "") or "check spelling"
                st.warning(
                    f"Spelling Notice for '{current_row['word']}': suggested spelling is '{sugg_text}'."
                )

            c1, c2, c3 = st.columns(3)
            with c1:
                if st.button("◀ Previous", width="stretch"):
                    st.session_state.card_idx = (st.session_state.card_idx - 1) % len(indices)
                    st.session_state.is_flipped = False
                    st.rerun()
            with c2:
                if st.button("🔄 Flip Card", width="stretch"):
                    st.session_state.is_flipped = not st.session_state.is_flipped
                    st.rerun()
            with c3:
                if st.button("Next ▶", width="stretch"):
                    st.session_state.card_idx = (st.session_state.card_idx + 1) % len(indices)
                    st.session_state.is_flipped = False
                    st.rerun()

            a1, a2 = st.columns(2)
            with a1:
                if st.button("✨ Generate AI Study Pack", width="stretch"):
                    with st.spinner(f"Generating meaning-verified sentences via {MODEL_NAME}..."):
                        pack, err = generate_flashcard_study_pack(api_key, current_row)
                    if err:
                        st.error(err)
                    else:
                        st.session_state.ai_cache[cache_key] = pack
                        st.session_state.is_flipped = True
                        st.rerun()
            with a2:
                is_learned = current_row["learned"] == "Yes"
                toggle_label = "↩️ Mark Unlearned" if is_learned else "✅ Mark as Learned"
                if st.button(toggle_label, width="stretch"):
                    st.session_state.df.at[active_df_idx, "learned"] = "No" if is_learned else "Yes"
                    st.session_state.is_flipped = False
                    st.rerun()

            if ai_pack:
                with st.expander("📦 View Synonyms & Antonyms JSON Output"):
                    st.json(ai_pack["synonyms_antonyms_json"])

    # -----------------------------------------------------------------------
    # Tab 2: Fill-in-the-Blank Quiz
    # -----------------------------------------------------------------------
    with tab_quiz:
        st.markdown("#### 🎯 Revision Quiz (Generated Only from Selected Filtered Words)")
        quiz_pool_df = filtered_df if not filtered_df.empty else df
        word_options = quiz_pool_df["word"].tolist()

        default_picks = word_options[: min(4, len(word_options))]
        selected_quiz_words = st.multiselect(
            "Select 2 to 6 words for your fill-in-the-blank quiz",
            options=word_options,
            default=default_picks,
            max_selections=6,
        )

        if st.button("🚀 Generate Fill-in-the-Blank Quiz"):
            if len(selected_quiz_words) < 2:
                st.warning("Please select at least 2 words to build a quiz.")
            else:
                selected_rows = quiz_pool_df[quiz_pool_df["word"].isin(selected_quiz_words)].sample(frac=1).reset_index(drop=True)
                with st.spinner(f"Creating quiz questions via {MODEL_NAME}..."):
                    items, q_err = generate_quiz_questions(api_key, selected_rows)
                if q_err:
                    st.error(q_err)
                else:
                    st.session_state.quiz_items = items
                    st.session_state.quiz_gen_id += 1
                    st.session_state.quiz_submitted = False
                    st.rerun()

        if st.session_state.quiz_items:
            with st.form("vocab_quiz_form"):
                gen_id = st.session_state.quiz_gen_id
                for i, q in enumerate(st.session_state.quiz_items):
                    st.markdown(
                        f'<div class="quiz-card"><strong>Q{i + 1}.</strong> {html.escape(q["sentence_with_blank"])}</div>',
                        unsafe_allow_html=True,
                    )
                    st.radio(
                        f"Choose answer for Q{i + 1}",
                        options=q["options"],
                        index=None,
                        key=f"quiz_radio_{gen_id}_{i}",
                        label_visibility="collapsed",
                    )

                submitted = st.form_submit_button("✅ Submit Quiz")
                if submitted:
                    st.session_state.quiz_submitted = True

            if st.session_state.quiz_submitted:
                correct = 0
                total_q = len(st.session_state.quiz_items)
                gen_id = st.session_state.quiz_gen_id
                for i, q in enumerate(st.session_state.quiz_items):
                    chosen = st.session_state.get(f"quiz_radio_{gen_id}_{i}")
                    if chosen == q["answer"]:
                        correct += 1
                        st.success(f"Q{i + 1} Correct ({q['answer']}): {q['explanation']}")
                    else:
                        shown = chosen if chosen else "(no option selected)"
                        st.error(
                            f"Q{i + 1} Incorrect — You chose '{shown}', correct answer is '{q['answer']}'. "
                            f"{q['explanation']}"
                        )
                score_pct = round((correct / total_q) * 100, 1) if total_q else 0.0
                st.info(f"Final Quiz Score (computed in Python): **{correct} / {total_q} ({score_pct}%)**")

    # -----------------------------------------------------------------------
    # Tab 3: Dataset Preview & Pandas Breakdown
    # -----------------------------------------------------------------------
    with tab_data:
        col_left, col_right = st.columns([2, 1])
        with col_left:
            st.markdown("#### 📋 Vocabulary Dataset Preview (`st.dataframe`)")
            preview_df = filtered_df.reset_index(drop=True)
            preview_df.insert(0, "#", range(1, len(preview_df) + 1))
            st.dataframe(preview_df, width="stretch", height=380, hide_index=True)
        with col_right:
            st.markdown("#### 📈 Pandas Level Breakdown")
            st.dataframe(stats["level_summary"], width="stretch", hide_index=True)

    # Responsible AI Notice
    st.markdown(
        """
        <div class="responsible-footer">
            <strong>Responsible AI &amp; Data Privacy Notice:</strong>
            Only the active vocabulary word or selected quiz words are sent to the Groq API (<code>openai/gpt-oss-20b</code>)—never the full CSV.
            All counts, filters, percentages, and quiz scores are computed deterministically with Pandas/Python.
            Prompts enforce safe, non-offensive educational examples and meaning-consistency verification. Do not upload personal or confidential data.
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
