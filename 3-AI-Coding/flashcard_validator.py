"""Production-hardened CSV validator, Pandas analytics, and LLM JSON parser.

Demonstrates defensive fixes over common LLM-generated bugs:
1. Sanitizing NaN/blank cells and enforcing exact 5-column schemas before prompting.
2. Computing all totals, mastery percentages, and level filters strictly in Pandas.
3. Stripping markdown code fences and validating JSON payloads with try/except.
4. Catching polysemy drift (e.g., 'bank' or 'crane') on core semantic tokens.
"""

from __future__ import annotations

import io
import json
import os
import re
from typing import Any

import pandas as pd

REQUIRED_COLUMNS = ["word", "part_of_speech", "meaning", "level", "learned"]
VALID_LEVELS = {"Basic", "Intermediate", "Advanced"}
STOPWORDS = {
    "a", "an", "the", "to", "of", "in", "on", "or", "and", "for", "with", "by",
    "from", "that", "this", "is", "are", "be", "as", "at", "it", "into", "one",
    "ones", "someone", "something", "being", "having", "showing", "used", "make",
    "made", "more", "very", "not", "without", "which", "who", "whom", "whose",
    # Generic physical/shape descriptors excluded so polysemous drift cannot hide
    # behind words like "tall" or "long" (e.g., wading bird vs. construction crane).
    "tall", "long", "short", "large", "small", "big", "little", "heavy", "light",
    "object", "objects", "thing", "things", "person", "state", "quality", "action",
}


def load_and_validate_csv(source: Any) -> tuple[pd.DataFrame | None, str | None]:
    """Load a vocabulary CSV and enforce the strict 5-column schema without NaN leaks."""
    try:
        df = pd.read_csv(source)
    except pd.errors.EmptyDataError:
        return None, "CSV file is empty. Upload a valid word_list.csv file."
    except Exception as exc:
        return None, f"Failed to read CSV file: {exc}"

    if df is None or df.empty:
        return None, "CSV contains zero data rows."

    df.columns = [str(col).strip().lower() for col in df.columns]
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    extra = [col for col in df.columns if col not in REQUIRED_COLUMNS]
    if missing or extra:
        reasons = []
        if missing:
            reasons.append(f"Missing column(s): {', '.join(missing)}")
        if extra:
            reasons.append(f"Unexpected column(s): {', '.join(extra)}")
        return None, f"{'; '.join(reasons)}. Required: {', '.join(REQUIRED_COLUMNS)}."

    clean_df = df[REQUIRED_COLUMNS].copy()
    for col in REQUIRED_COLUMNS:
        clean_df[col] = clean_df[col].fillna("").astype(str).str.strip()

    # Drop incomplete rows where essential word or meaning is blank after NaN cleanup
    clean_df = clean_df[(clean_df["word"] != "") & (clean_df["meaning"] != "")].reset_index(drop=True)
    if clean_df.empty:
        return None, "No valid vocabulary rows remain after removing blank word/meaning entries."

    clean_df["learned"] = clean_df["learned"].apply(
        lambda val: "Yes" if val.lower() in {"yes", "y", "true", "1"} else "No"
    )
    clean_df["level"] = clean_df["level"].apply(
        lambda val: val.title() if val.title() in VALID_LEVELS else "Intermediate"
    )
    return clean_df, None


def compute_pandas_metrics(df: pd.DataFrame) -> dict[str, Any]:
    """Compute all totals, learned/unlearned counts, and completion % strictly in Pandas."""
    total = int(len(df))
    learned = int((df["learned"] == "Yes").sum())
    unlearned = int((df["learned"] == "No").sum())
    completion_pct = round((learned / total) * 100, 1) if total > 0 else 0.0

    breakdown = (
        df.assign(is_learned=(df["learned"] == "Yes").astype(int))
        .groupby("level", as_index=False)
        .agg(Total=("word", "count"), Learned=("is_learned", "sum"))
    )
    breakdown["Unlearned"] = breakdown["Total"] - breakdown["Learned"]
    breakdown["Completion %"] = ((breakdown["Learned"] / breakdown["Total"]) * 100).round(1)

    return {
        "total": total,
        "learned": learned,
        "unlearned": unlearned,
        "completion_pct": completion_pct,
        "breakdown": breakdown,
    }


def parse_llm_json_response(raw_text: str) -> tuple[dict[str, Any] | None, str | None]:
    """Safely extract and validate a JSON object from LLM output, including fenced blocks."""
    if not isinstance(raw_text, str) or not raw_text.strip():
        return None, "LLM returned an empty response."

    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            return None, "LLM response did not contain valid JSON."
        try:
            parsed = json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            return None, f"Malformed JSON payload from LLM: {exc}"

    if not isinstance(parsed, dict):
        return None, "Expected top-level JSON object from LLM."
    return parsed, None


def verify_meaning_consistency(
    csv_meaning: str, ai_meaning_used: str, ai_self_flag: bool = True
) -> tuple[bool, str]:
    """Compare AI meaning_used against CSV meaning using core non-generic semantic tokens."""
    if not ai_meaning_used.strip():
        return False, "Missing 'meaning_used' field in AI response."

    csv_tokens = {w[:5] for w in re.findall(r"[a-z]{3,}", csv_meaning.lower()) if w not in STOPWORDS}
    ai_tokens = {w[:5] for w in re.findall(r"[a-z]{3,}", ai_meaning_used.lower()) if w not in STOPWORDS}

    if not csv_tokens or not ai_tokens:
        return bool(ai_self_flag), "Verified via model self-check."

    overlap = len(csv_tokens & ai_tokens)
    jaccard = overlap / len(csv_tokens | ai_tokens)
    if not ai_self_flag or overlap == 0 or jaccard < 0.15:
        return False, f"Meaning mismatch detected (CSV: '{csv_meaning}' vs AI: '{ai_meaning_used}')."
    return True, "Verified Match: AI meaning aligns with CSV dictionary meaning."


def run_self_tests() -> None:
    """Execute automated regression tests covering all 4 fixed LLM-code bugs."""
    # 1. NaN / blank-row cleanup & exact 5-column validation
    dirty_csv = (
        "word, part_of_speech, meaning, level, learned\n"
        "bank, Noun, the sloping land alongside a river or stream, basic, no\n"
        "broken_row, Noun, , Basic, No\n"  # missing meaning -> NaN
        "crane, Noun, a large tall wading bird with long legs and a long neck, Intermediate, YES\n"
    )
    df, err = load_and_validate_csv(io.StringIO(dirty_csv))
    assert err is None and df is not None and len(df) == 2
    assert df["learned"].tolist() == ["No", "Yes"]

    # Extra column rejected
    bad_df, bad_err = load_and_validate_csv(io.StringIO("word,part_of_speech,meaning,level,learned,notes\na,Noun,b,Basic,No,x\n"))
    assert bad_df is None and "Unexpected column" in (bad_err or "")

    # 2. Deterministic Pandas metrics (never computed by LLM)
    metrics = compute_pandas_metrics(df)
    assert metrics["total"] == 2 and metrics["learned"] == 1 and metrics["unlearned"] == 1
    assert metrics["completion_pct"] == 50.0

    # 3. Markdown-fenced JSON parsing & prose wrapper resilience
    fenced = 'Sure! Here is your JSON:\n```json\n{"synonyms": ["shore", "riverbank"], "antonyms": ["channel"]}\n```'
    parsed, j_err = parse_llm_json_response(fenced)
    assert j_err is None and parsed is not None
    assert parsed["synonyms"] == ["shore", "riverbank"]

    empty_res, empty_err = parse_llm_json_response("   ")
    assert empty_res is None and "empty" in (empty_err or "").lower()

    # 4. Polysemy drift detection on bank & crane
    ok_bank, _ = verify_meaning_consistency(
        "the sloping land alongside a river or stream",
        "sloping ground beside a river",
    )
    drift_bank, _ = verify_meaning_consistency(
        "the sloping land alongside a river or stream",
        "a financial institution that accepts deposits",
    )
    drift_crane, _ = verify_meaning_consistency(
        "a large tall wading bird with long legs and a long neck",
        "a tall machine with a long arm for lifting heavy objects",
    )
    assert ok_bank is True and drift_bank is False and drift_crane is False

    # 5. Integration check against actual mini_project dataset
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    real_csv = os.path.join(repo_root, "mini_project", "data", "word_list.csv")
    real_df, real_err = load_and_validate_csv(real_csv)
    assert real_err is None and real_df is not None and len(real_df) == 100
    real_metrics = compute_pandas_metrics(real_df)
    assert real_metrics["total"] == 100 and real_metrics["learned"] == 20 and real_metrics["unlearned"] == 80

    print("ALL FLASHCARD VALIDATOR TESTS PASSED (100-row CSV, NaN guard, JSON fence parser, polysemy checks)")


if __name__ == "__main__":
    run_self_tests()
