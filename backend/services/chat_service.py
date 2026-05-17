"""
Fluentify AI - Production-Ready Grammar Checker Service
=======================================================

Drop-in replacement for your existing services/chat_service.py file.

Main function:
- check_grammar(text, tone="natural", level="standard")

Keeps old compatibility:
- generate_chat_response(...)
- chat_response(...)
- generate_response(...)

The service:
- checks grammar, spelling, punctuation, clarity, tone and readability
- returns correctedText, bestVersion, detailed issues, recommendations and stats
- includes a local fallback so the app still works if the AI API is unavailable
"""

from __future__ import annotations

import json
import logging
import re
from collections import Counter
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Tuple

from services.llm_client import LLMServiceError, generate_ai_text


logger = logging.getLogger(__name__)

CHAT_SERVICE_VERSION = "5.0.0-grammar-checker-production"
MAX_INPUT_CHARACTERS = 12000
MAX_ISSUES_RETURNED = 80

SUPPORTED_TONES = {
    "natural": "Use natural, clear English. Keep the writing smooth but not over-polished.",
    "simple": "Use simple, easy-to-understand English. Prefer short and clear sentences.",
    "professional": "Use polished professional English suitable for emails, reports, and workplace writing.",
    "academic": "Use formal academic English suitable for university assignments. Keep the meaning and avoid unsupported claims.",
    "friendly": "Use warm, friendly English while keeping the grammar correct and clear.",
}

SUPPORTED_LEVELS = {
    "basic": "Fix only clear grammar, spelling, punctuation, and capitalisation mistakes.",
    "standard": "Fix grammar, spelling, punctuation, clarity, sentence flow, and awkward phrasing.",
    "advanced": "Fix grammar and improve clarity, sentence flow, word choice, readability, and overall polish while preserving meaning.",
}

ISSUE_TYPES = {
    "grammar",
    "spelling",
    "punctuation",
    "capitalisation",
    "clarity",
    "word choice",
    "sentence structure",
    "readability",
    "style",
}

SEVERITIES = {"low", "medium", "high"}

DEFAULT_TONE = "natural"
DEFAULT_LEVEL = "standard"


# ============================================================
# Text utilities
# ============================================================


def _normalise_text(text: Any) -> str:
    """Normalise user text without changing the meaning."""
    if text is None:
        return ""

    text = str(text).strip()
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{4,}", "\n\n", text)

    return text.strip()


def _normalise_choice(value: Any, allowed_values: Dict[str, str], default_value: str) -> str:
    selected = str(value or default_value).strip().lower()
    return selected if selected in allowed_values else default_value


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w']+\b", text or ""))


def _sentence_count(text: str) -> int:
    sentences = re.split(r"[.!?]+", text or "")
    return len([sentence for sentence in sentences if sentence.strip()])


def _character_count(text: str) -> int:
    return len(text or "")


def _average_sentence_length(text: str) -> float:
    words = _word_count(text)
    sentences = max(_sentence_count(text), 1)
    return round(words / sentences, 1)


def _similarity_score(original_text: str, corrected_text: str) -> float:
    ratio = SequenceMatcher(None, original_text, corrected_text).ratio()
    return round(ratio * 100, 1)


def _validate_input(clean_text: str) -> Optional[str]:
    if not clean_text:
        return "Please enter some text first."

    if len(clean_text) > MAX_INPUT_CHARACTERS:
        return f"Text is too long. Please keep it under {MAX_INPUT_CHARACTERS} characters."

    if _word_count(clean_text) == 0:
        return "Please enter text that contains at least one word."

    return None


# ============================================================
# JSON parsing and issue formatting
# ============================================================


def _safe_json_loads(text: str) -> Optional[Dict[str, Any]]:
    """
    Parse JSON from the AI response.
    Handles accidental ```json code fences or extra text around the JSON.
    """
    if not text:
        return None

    cleaned = str(text).strip()
    cleaned = re.sub(r"^```json\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"^```\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        pass

    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if not match:
        return None

    try:
        parsed = json.loads(match.group(0))
        return parsed if isinstance(parsed, dict) else None
    except Exception:
        return None


def _find_text_position(source_text: str, phrase: str) -> Tuple[Optional[int], Optional[int]]:
    """Best-effort match for highlighting a wrong phrase in the frontend."""
    if not source_text or not phrase:
        return None, None

    index = source_text.find(phrase)
    if index == -1:
        index = source_text.lower().find(str(phrase).lower())

    if index == -1:
        return None, None

    return index, index + len(phrase)


def _clean_issue_type(value: Any) -> str:
    issue_type = str(value or "grammar").strip().lower()
    return issue_type if issue_type in ISSUE_TYPES else "grammar"


def _clean_severity(value: Any) -> str:
    severity = str(value or "medium").strip().lower()
    return severity if severity in SEVERITIES else "medium"


def _normalise_issues(issues: Any, original_text: str) -> List[Dict[str, Any]]:
    """Make AI-returned issues safe and consistent for the frontend."""
    if not isinstance(issues, list):
        return []

    cleaned_issues: List[Dict[str, Any]] = []

    for issue in issues[:MAX_ISSUES_RETURNED]:
        if not isinstance(issue, dict):
            continue

        original = str(issue.get("original", "")).strip()
        suggestion = str(issue.get("suggestion", "")).strip()
        explanation = str(issue.get("explanation", "")).strip()

        if not original and not suggestion and not explanation:
            continue

        start_index = issue.get("startIndex")
        end_index = issue.get("endIndex")

        if not isinstance(start_index, int) or not isinstance(end_index, int):
            start_index, end_index = _find_text_position(original_text, original)

        cleaned_issues.append({
            "id": len(cleaned_issues) + 1,
            "type": _clean_issue_type(issue.get("type")),
            "original": original,
            "suggestion": suggestion,
            "explanation": explanation or "This part can be improved for clearer English.",
            "severity": _clean_severity(issue.get("severity")),
            "startIndex": start_index,
            "endIndex": end_index,
        })

    return cleaned_issues


def _normalise_recommendations(recommendations: Any) -> List[str]:
    if not isinstance(recommendations, list):
        return []

    cleaned: List[str] = []
    for item in recommendations:
        value = str(item).strip()
        if value and value not in cleaned:
            cleaned.append(value)

    return cleaned[:6]


# ============================================================
# Scoring and stats
# ============================================================


def _estimate_score(issues: List[Dict[str, Any]], original_text: str) -> int:
    words = max(_word_count(original_text), 1)

    severity_weight = {
        "low": 0.6,
        "medium": 1.0,
        "high": 1.6,
    }

    weighted_issues = sum(severity_weight.get(issue.get("severity", "medium"), 1.0) for issue in issues)
    error_rate = weighted_issues / words

    if weighted_issues == 0:
        return 100

    score = 100 - round(error_rate * 180)
    return max(45, min(99, score))


def _readability_label(avg_sentence_length: float) -> str:
    if avg_sentence_length <= 14:
        return "easy"
    if avg_sentence_length <= 22:
        return "clear"
    if avg_sentence_length <= 30:
        return "slightly long"
    return "hard to read"


def _build_stats(original_text: str, corrected_text: str, issues: List[Dict[str, Any]]) -> Dict[str, Any]:
    original_avg = _average_sentence_length(original_text)
    corrected_avg = _average_sentence_length(corrected_text)
    issue_type_counts = Counter(issue.get("type", "grammar") for issue in issues)
    severity_counts = Counter(issue.get("severity", "medium") for issue in issues)

    return {
        "originalWordCount": _word_count(original_text),
        "correctedWordCount": _word_count(corrected_text),
        "originalCharacterCount": _character_count(original_text),
        "correctedCharacterCount": _character_count(corrected_text),
        "originalSentenceCount": _sentence_count(original_text),
        "correctedSentenceCount": _sentence_count(corrected_text),
        "originalAverageSentenceLength": original_avg,
        "correctedAverageSentenceLength": corrected_avg,
        "originalReadability": _readability_label(original_avg),
        "correctedReadability": _readability_label(corrected_avg),
        "issueCount": len(issues),
        "issueTypeCounts": dict(issue_type_counts),
        "severityCounts": dict(severity_counts),
        "similarityScore": _similarity_score(original_text, corrected_text),
        "grammarScore": _estimate_score(issues, original_text),
        "changed": original_text.strip() != corrected_text.strip(),
    }


def _build_summary(issue_count: int, score: int, used_fallback: bool) -> str:
    if issue_count == 0:
        base = "No major grammar problems were found. The text looks clear."
    elif issue_count == 1:
        base = f"1 grammar or writing issue was found. Grammar score: {score}/100."
    else:
        base = f"{issue_count} grammar or writing issues were found. Grammar score: {score}/100."

    if used_fallback:
        return base + " Basic fallback checking was used because the AI service was unavailable."

    return base


# ============================================================
# Local fallback checker
# ============================================================


def _add_issue(
    issues: List[Dict[str, Any]],
    issue_type: str,
    original: str,
    suggestion: str,
    explanation: str,
    severity: str,
    source_text: str,
) -> None:
    start_index, end_index = _find_text_position(source_text, original)
    issues.append({
        "id": len(issues) + 1,
        "type": issue_type,
        "original": original,
        "suggestion": suggestion,
        "explanation": explanation,
        "severity": severity,
        "startIndex": start_index,
        "endIndex": end_index,
    })


def _apply_rule(corrected: str, issues: List[Dict[str, Any]], rule: Dict[str, str], source_text: str) -> str:
    pattern = rule["pattern"]
    replacement = rule["replacement"]

    matches = list(re.finditer(pattern, corrected, flags=re.IGNORECASE))
    for match in matches:
        original = match.group(0)
        suggestion = replacement

        _add_issue(
            issues=issues,
            issue_type=rule["type"],
            original=original,
            suggestion=suggestion,
            explanation=rule["message"],
            severity=rule.get("severity", "medium"),
            source_text=source_text,
        )

    return re.sub(pattern, replacement, corrected, flags=re.IGNORECASE)


def _capitalise_sentence_starts(text: str) -> str:
    """Capitalise the first letter after sentence punctuation."""
    if not text:
        return text

    text = text[0].upper() + text[1:]

    def repl(match: re.Match[str]) -> str:
        return match.group(1) + match.group(2).upper()

    return re.sub(r"([.!?]\s+)([a-z])", repl, text)


def _local_grammar_fallback(text: str) -> Tuple[str, List[Dict[str, Any]], List[str], str]:
    """
    Local fallback if the AI service is unavailable.
    It is not as strong as the AI checker, but it keeps the app usable.
    """
    corrected = text
    issues: List[Dict[str, Any]] = []

    simple_rules = [
        {
            "pattern": r"\bi\b",
            "replacement": "I",
            "type": "capitalisation",
            "message": "The pronoun 'I' should be capitalised.",
            "severity": "medium",
        },
        {
            "pattern": r"\bi has\b",
            "replacement": "I have",
            "type": "grammar",
            "message": "Use 'I have' instead of 'I has'.",
            "severity": "high",
        },
        {
            "pattern": r"\ba apple\b",
            "replacement": "an apple",
            "type": "grammar",
            "message": "Use 'an' before a vowel sound.",
            "severity": "medium",
        },
        {
            "pattern": r"\bgrammer\b|\bgrmmer\b",
            "replacement": "grammar",
            "type": "spelling",
            "message": "This word should be spelled as 'grammar'.",
            "severity": "medium",
        },
        {
            "pattern": r"\bcher\b|\bcheker\b|\bchecker\s+service\b",
            "replacement": "checker service",
            "type": "spelling",
            "message": "Use 'checker service' for the grammar checker tool.",
            "severity": "low",
        },
        {
            "pattern": r"\bwritinbg\b|\bwritingb\b",
            "replacement": "writing",
            "type": "spelling",
            "message": "This word should be spelled as 'writing'.",
            "severity": "medium",
        },
        {
            "pattern": r"\bouput\b",
            "replacement": "output",
            "type": "spelling",
            "message": "This word should be spelled as 'output'.",
            "severity": "medium",
        },
        {
            "pattern": r"\bhight\s+liht\b|\bhightlight\b",
            "replacement": "highlight",
            "type": "spelling",
            "message": "This word should be spelled as 'highlight'.",
            "severity": "medium",
        },
        {
            "pattern": r"\bredy\b",
            "replacement": "ready",
            "type": "spelling",
            "message": "This word should be spelled as 'ready'.",
            "severity": "medium",
        },
        {
            "pattern": r"\brecieve\b",
            "replacement": "receive",
            "type": "spelling",
            "message": "This word should be spelled as 'receive'.",
            "severity": "medium",
        },
        {
            "pattern": r"\bteh\b",
            "replacement": "the",
            "type": "spelling",
            "message": "This word should be spelled as 'the'.",
            "severity": "medium",
        },
        {
            "pattern": r"\bdont\b",
            "replacement": "don't",
            "type": "punctuation",
            "message": "This contraction needs an apostrophe.",
            "severity": "medium",
        },
        {
            "pattern": r"\bcant\b",
            "replacement": "can't",
            "type": "punctuation",
            "message": "This contraction needs an apostrophe.",
            "severity": "medium",
        },
        {
            "pattern": r"\bwont\b",
            "replacement": "won't",
            "type": "punctuation",
            "message": "This contraction needs an apostrophe.",
            "severity": "medium",
        },
        {
            "pattern": r"\bim\b",
            "replacement": "I'm",
            "type": "punctuation",
            "message": "This contraction needs an apostrophe and capitalisation.",
            "severity": "medium",
        },
    ]

    for rule in simple_rules:
        corrected = _apply_rule(corrected, issues, rule, source_text=text)

    before_spacing = corrected
    corrected = re.sub(r"\s+([,.!?;:])", r"\1", corrected)
    corrected = re.sub(r"([.!?])([A-Za-z])", r"\1 \2", corrected)
    corrected = re.sub(r" {2,}", " ", corrected)

    if corrected != before_spacing:
        _add_issue(
            issues=issues,
            issue_type="punctuation",
            original="spacing around punctuation",
            suggestion="Correct punctuation spacing",
            explanation="Punctuation should not have extra spaces before it, and sentences need spacing after full stops.",
            severity="low",
            source_text=text,
        )

    capitalised = _capitalise_sentence_starts(corrected)
    if capitalised != corrected:
        _add_issue(
            issues=issues,
            issue_type="capitalisation",
            original="sentence start",
            suggestion="Capitalise sentence starts",
            explanation="The first word of a sentence should start with a capital letter.",
            severity="low",
            source_text=text,
        )
        corrected = capitalised

    recommendations = [
        "Review each highlighted issue before accepting the final version.",
        "Use the best version when you want smoother and clearer writing.",
        "Connect the AI API key for deeper grammar, clarity, and tone checking.",
    ]

    feedback = "Basic grammar checks were applied using the local fallback."
    return corrected.strip(), issues[:MAX_ISSUES_RETURNED], recommendations, feedback


# ============================================================
# Prompt builder
# ============================================================


def _build_grammar_checker_instructions(tone: str, level: str) -> str:
    tone_instruction = SUPPORTED_TONES.get(tone, SUPPORTED_TONES[DEFAULT_TONE])
    level_instruction = SUPPORTED_LEVELS.get(level, SUPPORTED_LEVELS[DEFAULT_LEVEL])

    return f"""
You are Fluentify AI Grammar Checker, a careful English writing assistant.

Your task:
Check the user's writing and return a detailed grammar-check result.

Tone instruction:
{tone_instruction}

Correction level:
{level_instruction}

Check these areas:
- grammar
- spelling
- punctuation
- capitalisation
- sentence structure
- word choice
- awkward phrasing
- clarity
- repetition
- readability
- tone consistency

Important safety and quality rules:
- Keep the user's original meaning.
- Do not invent new facts, names, dates, sources, examples, or statistics.
- Do not add unsupported academic references.
- Do not change the user's intention.
- Do not over-polish casual writing.
- If the text is academic, keep it formal but still understandable.
- If the text is simple or conversational, keep it natural.
- Return only valid JSON.
- Do not include markdown.
- Do not include any explanation outside the JSON object.

Return JSON exactly using this structure:
{{
  "correctedText": "Full corrected version. Fix mistakes, but stay close to the original wording.",
  "bestVersion": "Best improved version. Make it clearer, smoother, and more natural while preserving meaning.",
  "overallFeedback": "One short paragraph explaining the main writing quality and what improved.",
  "issues": [
    {{
      "type": "grammar | spelling | punctuation | capitalisation | clarity | word choice | sentence structure | readability | style",
      "original": "exact wrong text from the user",
      "suggestion": "recommended correction",
      "explanation": "simple explanation of the issue",
      "severity": "low | medium | high"
    }}
  ],
  "recommendations": [
    "Clear practical recommendation 1",
    "Clear practical recommendation 2",
    "Clear practical recommendation 3"
  ]
}}
""".strip()


def _build_user_prompt(clean_text: str) -> str:
    return f"""
Check and correct this text:

{clean_text}
""".strip()


# ============================================================
# Main public function
# ============================================================


def check_grammar(text: Any, tone: str = "natural", level: str = "standard") -> Dict[str, Any]:
    clean_text = _normalise_text(text)
    validation_error = _validate_input(clean_text)

    if validation_error:
        return {
            "status": "error",
            "error": validation_error,
        }

    selected_tone = _normalise_choice(tone, SUPPORTED_TONES, DEFAULT_TONE)
    selected_level = _normalise_choice(level, SUPPORTED_LEVELS, DEFAULT_LEVEL)

    used_fallback = False

    try:
        instructions = _build_grammar_checker_instructions(
            tone=selected_tone,
            level=selected_level,
        )
        user_prompt = _build_user_prompt(clean_text)

        ai_response = generate_ai_text(
            instructions=instructions,
            user_input=user_prompt,
            max_output_tokens=2600,
            temperature=0.15,
        )

        parsed = _safe_json_loads(ai_response)
        if not parsed:
            raise LLMServiceError("The AI did not return valid JSON.")

        corrected_text = _normalise_text(parsed.get("correctedText", ""))
        best_version = _normalise_text(parsed.get("bestVersion", corrected_text))
        overall_feedback = str(parsed.get("overallFeedback", "")).strip()
        issues = _normalise_issues(parsed.get("issues", []), clean_text)
        recommendations = _normalise_recommendations(parsed.get("recommendations", []))

        if not corrected_text:
            raise LLMServiceError("The AI returned an empty corrected text.")

        if not best_version:
            best_version = corrected_text

        if not overall_feedback:
            overall_feedback = "The text was checked for grammar, clarity, punctuation, and sentence flow."

        if not recommendations:
            recommendations = [
                "Review the highlighted issues before using the final text.",
                "Use the best version if you want a smoother final answer.",
                "Keep the corrected version if you want to stay closer to your original wording.",
            ]

    except LLMServiceError as error:
        logger.warning("AI grammar checker unavailable: %s", error)
        used_fallback = True
        corrected_text, issues, recommendations, overall_feedback = _local_grammar_fallback(clean_text)
        best_version = corrected_text

    except Exception:
        logger.exception("Grammar checker service failed")
        used_fallback = True
        corrected_text, issues, recommendations, overall_feedback = _local_grammar_fallback(clean_text)
        best_version = corrected_text

    stats = _build_stats(clean_text, corrected_text, issues)
    summary = _build_summary(
        issue_count=stats["issueCount"],
        score=stats["grammarScore"],
        used_fallback=used_fallback,
    )

    result_blocks = [
        {
            "type": "text",
            "title": "Corrected text",
            "description": "A corrected version that stays close to your original writing.",
            "content": corrected_text,
        },
        {
            "type": "text",
            "title": "Best version",
            "description": "A smoother version with better grammar, clarity, and flow.",
            "content": best_version,
        },
        {
            "type": "issues",
            "title": "Grammar highlights",
            "description": "Mistakes and suggested corrections for the frontend to display.",
            "items": issues,
        },
        {
            "type": "list",
            "title": "Recommendations",
            "description": "Practical advice to improve the final writing.",
            "items": recommendations,
        },
        {
            "type": "stats",
            "title": "Writing stats",
            "description": "Useful numbers for result cards in the UI.",
            "content": stats,
        },
    ]

    return {
        "status": "success",
        "chatServiceVersion": CHAT_SERVICE_VERSION,
        "toolType": "grammar-checker",
        "tone": selected_tone,
        "level": selected_level,
        "supportedTones": list(SUPPORTED_TONES.keys()),
        "supportedLevels": list(SUPPORTED_LEVELS.keys()),

        "originalText": clean_text,
        "correctedText": corrected_text,
        "bestVersion": best_version,

        # Old frontend compatibility
        "response": best_version,

        "overallFeedback": overall_feedback,
        "issues": issues,
        "recommendations": recommendations,
        "stats": stats,
        "summary": summary,
        "resultBlocks": result_blocks,
        "usedFallback": used_fallback,
        "safeUseNote": (
            "Use this as grammar support. Review the final text before submitting, "
            "especially for academic, legal, medical, or professional writing."
        ),
    }


# ============================================================
# Backwards-compatible function names
# ============================================================


def generate_chat_response(
    text: Any,
    action: str = "grammar",
    tone: str = "natural",
    output_format: str = "plain",
    purpose: str = "general writing",
    audience: str = "general readers",
    level: str = "standard",
) -> Dict[str, Any]:
    """
    Keeps your old /api/chat route working.
    The backend now behaves as a grammar checker.
    """
    return check_grammar(text=text, tone=tone, level=level)


def chat_response(text: Any, action: str = "grammar", tone: str = "natural") -> Dict[str, Any]:
    return generate_chat_response(text=text, action=action, tone=tone)


def generate_response(text: Any, action: str = "grammar", tone: str = "natural") -> Dict[str, Any]:
    return generate_chat_response(text=text, action=action, tone=tone)
