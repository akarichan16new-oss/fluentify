import re

try:
    from services.llm_client import generate_ai_text, LLMServiceError
except Exception:
    generate_ai_text = None

    class LLMServiceError(Exception):
        pass


# ============================================================
# Fluentify AI - Human Writing Improvement Service
# ============================================================
# Purpose:
# - Improve grammar
# - Improve clarity
# - Improve sentence flow
# - Make writing sound more natural
# - Support tone changes
# - Support simple, academic, professional, friendly writing
#
# Important:
# This tool is for writing improvement.
# It should NOT be promoted as:
# - an AI detector bypass tool
# - an undetectable writing tool
# - a tool for academic cheating
# ============================================================


HUMANIZER_VERSION = "4.0.0-natural-writing-ready"


MAX_INPUT_CHARACTERS = 12000
DEFAULT_TONE = "natural"
DEFAULT_LEVEL = "standard"


SUPPORTED_TONES = {
    "natural": {
        "label": "Natural",
        "instruction": (
            "Use a natural, clear, human-sounding tone. The writing should feel smooth, "
            "readable, and realistic without sounding too formal or robotic."
        ),
    },
    "simple": {
        "label": "Simple",
        "instruction": (
            "Use simple vocabulary, short sentences, and clear explanations. Make the text "
            "easy to understand for general readers."
        ),
    },
    "professional": {
        "label": "Professional",
        "instruction": (
            "Use a polished, confident, and respectful tone suitable for work, business, "
            "applications, reports, and formal communication."
        ),
    },
    "academic": {
        "label": "Academic",
        "instruction": (
            "Use a clear academic tone suitable for university work. Keep the writing formal, "
            "but avoid unnecessary complexity. Do not add fake references or unsupported claims."
        ),
    },
    "friendly": {
        "label": "Friendly",
        "instruction": (
            "Use a warm, approachable, and friendly tone. Make the text sound personal and "
            "easy to read while keeping the meaning accurate."
        ),
    },
    "confident": {
        "label": "Confident",
        "instruction": (
            "Use a direct, confident, and clear tone. Remove weak phrasing while keeping the "
            "text respectful and accurate."
        ),
    },
}


SUPPORTED_LEVELS = {
    "light": {
        "label": "Light edit",
        "instruction": (
            "Make small improvements only. Keep the original wording and structure as much "
            "as possible."
        ),
    },
    "standard": {
        "label": "Standard rewrite",
        "instruction": (
            "Improve grammar, clarity, tone, sentence flow, and readability while keeping "
            "the original meaning and structure."
        ),
    },
    "strong": {
        "label": "Strong rewrite",
        "instruction": (
            "Rewrite more noticeably for stronger clarity, smoother flow, and better readability. "
            "Keep the same facts, meaning, and intention."
        ),
    },
    "grammar": {
        "label": "Grammar fix",
        "instruction": (
            "Focus mainly on grammar, spelling, punctuation, and sentence correction. Do not "
            "heavily rewrite the text."
        ),
    },
    "concise": {
        "label": "Concise rewrite",
        "instruction": (
            "Make the text clearer and shorter. Remove repetition, filler, and unnecessary words "
            "while preserving the main meaning."
        ),
    },
    "expand": {
        "label": "Expanded rewrite",
        "instruction": (
            "Add smoother development and clearer explanation. Do not invent new facts. Only "
            "expand ideas that are already present in the original text."
        ),
    },
    "human": {
        "label": "Natural human-style rewrite",
        "instruction": (
            "Make the text sound more natural, fluent, and human-written. Vary sentence rhythm, "
            "avoid stiff phrasing, remove robotic transitions, and keep the writer's original meaning."
        ),
    },
}


AI_STYLE_PHRASES = [
    "it is important to note",
    "in today's world",
    "plays a crucial role",
    "it can be seen that",
    "this highlights the importance",
    "moreover",
    "furthermore",
    "in conclusion",
    "overall, it is clear",
    "a wide range of",
    "various factors",
    "significant impact",
    "in order to",
]


FORMAL_REPLACEMENTS = {
    "utilize": "use",
    "utilise": "use",
    "commence": "start",
    "terminate": "end",
    "demonstrates": "shows",
    "approximately": "about",
    "numerous": "many",
    "assist": "help",
    "purchase": "buy",
    "individuals": "people",
    "in order to": "to",
    "due to the fact that": "because",
}


# ============================================================
# Basic text utilities
# ============================================================

def _normalise_text(text):
    if text is None:
        return ""

    text = str(text)
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = text.strip()

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{4,}", "\n\n", text)

    cleaned_lines = []
    for line in text.split("\n"):
        cleaned_lines.append(line.strip())

    return "\n".join(cleaned_lines).strip()


def _normalise_choice(value, allowed_values, default_value):
    selected = str(value or default_value).lower().strip()
    if selected not in allowed_values:
        selected = default_value
    return selected


def _safe_context(value, default_value, max_length=120):
    value = str(value or default_value).strip()
    value = re.sub(r"[\x00-\x1f\x7f]", "", value)

    if not value:
        return default_value

    return value[:max_length]


def _word_count(text):
    return len(re.findall(r"\b[\w']+\b", text or ""))


def _sentence_count(text):
    sentences = re.split(r"[.!?]+", text or "")
    sentences = [s.strip() for s in sentences if s.strip()]
    return len(sentences)


def _paragraph_count(text):
    paragraphs = [p.strip() for p in (text or "").split("\n") if p.strip()]
    return len(paragraphs)


def _character_count(text):
    return len(text or "")


def _average_sentence_length(text):
    words = _word_count(text)
    sentences = max(_sentence_count(text), 1)
    return round(words / sentences, 1)


def _reading_time_seconds(text):
    words = _word_count(text)
    return max(1, round((words / 200) * 60))


def _length_change_percentage(original_text, rewritten_text):
    original_words = max(_word_count(original_text), 1)
    rewritten_words = _word_count(rewritten_text)
    return round(((rewritten_words - original_words) / original_words) * 100, 1)


def _lexical_variety(text):
    words = re.findall(r"\b[a-zA-Z']+\b", text.lower())
    if not words:
        return 0
    unique_words = set(words)
    return round(len(unique_words) / len(words), 2)


def _count_ai_style_phrases(text):
    lower_text = (text or "").lower()
    count = 0

    for phrase in AI_STYLE_PHRASES:
        if phrase in lower_text:
            count += 1

    return count


def _remove_model_wrappers(text):
    cleaned = _normalise_text(text)

    cleaned = re.sub(r"^```[a-zA-Z]*\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)

    intro_patterns = [
        r"^here is the rewritten text:\s*",
        r"^here is a rewritten version:\s*",
        r"^rewritten text:\s*",
        r"^improved version:\s*",
        r"^humanized version:\s*",
        r"^humanised version:\s*",
        r"^sure,?\s*here'?s.*?:\s*",
    ]

    for pattern in intro_patterns:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE | re.DOTALL)

    return cleaned.strip()


def _validate_input(clean_text):
    if not clean_text:
        return "Please enter some text first."

    if len(clean_text) > MAX_INPUT_CHARACTERS:
        return f"Text is too long. Please keep it under {MAX_INPUT_CHARACTERS} characters."

    return None


# ============================================================
# Prompt builder
# ============================================================

def _build_humanizer_instructions(tone, level, purpose, audience):
    tone_data = SUPPORTED_TONES.get(tone, SUPPORTED_TONES[DEFAULT_TONE])
    level_data = SUPPORTED_LEVELS.get(level, SUPPORTED_LEVELS[DEFAULT_LEVEL])

    return f"""
You are Fluentify AI, a professional writing improvement assistant.

Rewrite the user's text for this purpose:
{purpose}

Target audience:
{audience}

Tone requirement:
{tone_data["instruction"]}

Editing level:
{level_data["instruction"]}

Natural writing rules:
- Make the text sound fluent, natural, and human-written.
- Use varied sentence length where appropriate.
- Avoid robotic, repetitive, or overly polished phrasing.
- Avoid generic AI-style phrases such as "it is important to note" unless truly needed.
- Use clear everyday wording where possible.
- Keep the writer's original voice when possible.
- Keep the text believable, direct, and easy to read.
- Do not add fake emotion, fake examples, fake statistics, or fake citations.
- Do not add new facts that are not in the original text.
- Do not change names, dates, numbers, locations, or technical terms.
- Do not change the user's intention.
- Do not remove important meaning.
- Do not make the text sound like a marketing advert unless the original purpose requires it.

Academic safety rules:
- Do not help the user misrepresent authorship.
- Do not claim the output will bypass AI detectors.
- Do not claim the output is undetectable.
- For academic text, keep the meaning accurate and encourage review before submission.

Formatting rules:
- Return only the rewritten text.
- Do not add explanations before or after the rewritten text.
- Do not use markdown headings unless the original text already uses headings.
- Keep useful paragraph breaks.
- If the original text is short, keep the output short.
- If the original text is an email, keep it email-like.
- If the original text is casual, do not make it too formal.
- If the original text is academic, keep it formal but readable.
""".strip()


def _build_user_prompt(clean_text):
    return f"""
Rewrite this text:

{text_block_start}
{clean_text}
{text_block_end}
""".strip()


text_block_start = "<original_text>"
text_block_end = "</original_text>"


def _estimate_max_tokens(clean_text, level):
    words = _word_count(clean_text)

    if level == "expand":
        return min(3000, max(900, words * 3))

    if level == "concise":
        return min(2200, max(700, words * 2))

    return min(2600, max(800, words * 3))


# ============================================================
# Local fallback rewrite
# ============================================================

def _local_fallback_rewrite(text, tone="natural", level="standard"):
    """
    Basic local fallback.
    This is not as strong as the AI model, but it keeps the app working
    if the AI service/API key is missing.
    """

    rewritten = _normalise_text(text)

    for old, new in FORMAL_REPLACEMENTS.items():
        rewritten = re.sub(
            rf"\b{re.escape(old)}\b",
            new,
            rewritten,
            flags=re.IGNORECASE,
        )

    rewritten = re.sub(r"\s+([,.!?;:])", r"\1", rewritten)
    rewritten = re.sub(r"([.!?])([A-Za-z])", r"\1 \2", rewritten)
    rewritten = re.sub(r"\bi am\b", "I am", rewritten, flags=re.IGNORECASE)
    rewritten = re.sub(r"\bi\b", "I", rewritten)

    if level == "concise":
        rewritten = re.sub(r"\bvery very\b", "very", rewritten, flags=re.IGNORECASE)
        rewritten = re.sub(r"\breally really\b", "really", rewritten, flags=re.IGNORECASE)

    if tone == "professional":
        rewritten = rewritten.replace("I want to", "I would like to")

    if rewritten:
        rewritten = rewritten[0].upper() + rewritten[1:]

    return rewritten.strip()


# ============================================================
# Output builders
# ============================================================

def _build_stats(original_text, rewritten_text):
    original_words = _word_count(original_text)
    rewritten_words = _word_count(rewritten_text)

    return {
        "originalWordCount": original_words,
        "humanizedWordCount": rewritten_words,
        "wordDifference": rewritten_words - original_words,
        "lengthChangePercentage": _length_change_percentage(original_text, rewritten_text),

        "originalCharacterCount": _character_count(original_text),
        "humanizedCharacterCount": _character_count(rewritten_text),

        "originalSentenceCount": _sentence_count(original_text),
        "humanizedSentenceCount": _sentence_count(rewritten_text),

        "originalParagraphCount": _paragraph_count(original_text),
        "humanizedParagraphCount": _paragraph_count(rewritten_text),

        "originalAverageSentenceLength": _average_sentence_length(original_text),
        "humanizedAverageSentenceLength": _average_sentence_length(rewritten_text),

        "originalLexicalVariety": _lexical_variety(original_text),
        "humanizedLexicalVariety": _lexical_variety(rewritten_text),

        "estimatedReadingTimeSeconds": _reading_time_seconds(rewritten_text),
        "aiStylePhraseCount": _count_ai_style_phrases(rewritten_text),
    }


def _build_changes(original_text, rewritten_text, tone, level):
    changes = []

    if original_text.strip() != rewritten_text.strip():
        changes.append("Improved grammar, wording, and sentence flow.")

    if tone == "natural":
        changes.append("Made the text sound more natural and readable.")

    if tone == "simple":
        changes.append("Used simpler wording where possible.")

    if tone == "professional":
        changes.append("Adjusted the writing for a more professional tone.")

    if tone == "academic":
        changes.append("Kept the writing formal and suitable for academic use.")

    if tone == "friendly":
        changes.append("Made the tone warmer and more approachable.")

    if level == "grammar":
        changes.append("Focused mainly on grammar, spelling, and punctuation.")

    if level == "concise":
        changes.append("Removed unnecessary wording and repetition.")

    if level == "expand":
        changes.append("Added smoother explanation without inventing new facts.")

    if level == "human":
        changes.append("Reduced stiff phrasing and improved natural sentence rhythm.")

    if _average_sentence_length(rewritten_text) < _average_sentence_length(original_text):
        changes.append("Made some sentences easier to follow.")

    unique_changes = []
    for change in changes:
        if change not in unique_changes:
            unique_changes.append(change)

    if not unique_changes:
        unique_changes.append("Only light improvements were needed because the text was already clear.")

    return unique_changes


def _build_quality_checks(original_text, rewritten_text, used_fallback=False):
    checks = []

    original_words = _word_count(original_text)
    rewritten_words = _word_count(rewritten_text)

    if used_fallback:
        checks.append({
            "type": "warning",
            "message": "The local fallback was used because the AI service was unavailable. For best results, check your AI API key.",
        })

    if rewritten_words == 0:
        checks.append({
            "type": "error",
            "message": "The rewritten text is empty.",
        })

    if original_words > 30 and rewritten_words > original_words * 1.8:
        checks.append({
            "type": "warning",
            "message": "The rewritten text is much longer than the original. Check that no extra meaning was added.",
        })

    if original_words > 40 and rewritten_words < original_words * 0.45:
        checks.append({
            "type": "warning",
            "message": "The rewritten text is much shorter than the original. Check that important meaning was not removed.",
        })

    if _count_ai_style_phrases(rewritten_text) >= 3:
        checks.append({
            "type": "warning",
            "message": "The rewritten text still contains some formal or generic phrases. You may want to rewrite again using the human level.",
        })

    if original_text.strip() == rewritten_text.strip():
        checks.append({
            "type": "info",
            "message": "The output is very close to the original. Try a stronger level if you want a bigger rewrite.",
        })

    if not checks:
        checks.append({
            "type": "success",
            "message": "The text was rewritten successfully.",
        })

    return checks


def _build_human_writing_checks(rewritten_text):
    checks = []

    avg_sentence = _average_sentence_length(rewritten_text)
    ai_phrase_count = _count_ai_style_phrases(rewritten_text)
    lexical_variety = _lexical_variety(rewritten_text)

    if 8 <= avg_sentence <= 24:
        checks.append("Sentence length looks natural and readable.")
    else:
        checks.append("Review sentence length. Some sentences may be too short or too long.")

    if ai_phrase_count == 0:
        checks.append("No common generic AI-style phrases were found.")
    else:
        checks.append("Some formal or generic phrases may still need manual review.")

    if lexical_variety >= 0.45:
        checks.append("Vocabulary variety looks reasonable.")
    else:
        checks.append("Vocabulary may be repetitive, so consider another rewrite.")

    checks.append("Review the final text to make sure it still matches your own meaning.")

    return checks


def _build_suggestions(tone, level):
    suggestions = [
        "Read the rewritten text before using it.",
        "Check names, dates, numbers, and technical terms.",
        "Make sure the final version still matches your intended meaning.",
    ]

    if tone == "academic":
        suggestions.append("For academic work, add your own references where needed.")

    if tone == "professional":
        suggestions.append("For professional use, check that the tone matches the recipient.")

    if level == "expand":
        suggestions.append("Check that the expanded version does not go beyond your original idea.")

    if level == "concise":
        suggestions.append("Check that the shorter version has not removed an important point.")

    return suggestions


def _build_summary(tone, level, original_text, rewritten_text, used_fallback):
    fallback_note = " A local fallback was used because the AI service was unavailable." if used_fallback else ""

    return (
        f"Your text was rewritten using a {tone} tone and {level} edit level. "
        f"Original length: {_word_count(original_text)} words. "
        f"Rewritten length: {_word_count(rewritten_text)} words."
        f"{fallback_note}"
    )


def _build_result_blocks(rewritten_text, changes, suggestions, human_writing_checks):
    return [
        {
            "type": "text",
            "title": "Rewritten text",
            "content": rewritten_text,
        },
        {
            "type": "list",
            "title": "What changed",
            "items": changes,
        },
        {
            "type": "list",
            "title": "Human writing checks",
            "items": human_writing_checks,
        },
        {
            "type": "list",
            "title": "Before you use it",
            "items": suggestions,
        },
    ]


# ============================================================
# Main public function
# ============================================================

def humanize_text(
    text,
    tone="natural",
    level="standard",
    purpose="general writing",
    audience="general readers",
):
    clean_text = _normalise_text(text)
    validation_error = _validate_input(clean_text)

    if validation_error:
        return {
            "status": "error",
            "error": validation_error,
        }

    selected_tone = _normalise_choice(tone, SUPPORTED_TONES, DEFAULT_TONE)
    selected_level = _normalise_choice(level, SUPPORTED_LEVELS, DEFAULT_LEVEL)

    clean_purpose = _safe_context(purpose, "general writing")
    clean_audience = _safe_context(audience, "general readers")

    used_fallback = False

    try:
        if generate_ai_text is None:
            raise LLMServiceError("AI client is not available.")

        instructions = _build_humanizer_instructions(
            tone=selected_tone,
            level=selected_level,
            purpose=clean_purpose,
            audience=clean_audience,
        )

        user_prompt = _build_user_prompt(clean_text)

        rewritten_text = generate_ai_text(
            instructions=instructions,
            user_input=user_prompt,
            max_output_tokens=_estimate_max_tokens(clean_text, selected_level),
            temperature=0.55,
        )

        rewritten_text = _remove_model_wrappers(rewritten_text)

        if not rewritten_text:
            raise LLMServiceError("AI returned an empty response.")

    except LLMServiceError:
        used_fallback = True
        rewritten_text = _local_fallback_rewrite(
            clean_text,
            tone=selected_tone,
            level=selected_level,
        )

    except Exception as error:
        print("Humanizer service error:", error)
        used_fallback = True
        rewritten_text = _local_fallback_rewrite(
            clean_text,
            tone=selected_tone,
            level=selected_level,
        )

    if not rewritten_text:
        return {
            "status": "error",
            "error": "Something went wrong while rewriting the text. Please try again.",
        }

    stats = _build_stats(clean_text, rewritten_text)
    changes = _build_changes(clean_text, rewritten_text, selected_tone, selected_level)
    suggestions = _build_suggestions(selected_tone, selected_level)
    quality_checks = _build_quality_checks(clean_text, rewritten_text, used_fallback)
    human_writing_checks = _build_human_writing_checks(rewritten_text)

    return {
        "status": "success",
        "humanizerVersion": HUMANIZER_VERSION,
        "toolType": "writing-improvement-humanizer",

        "tone": selected_tone,
        "toneLabel": SUPPORTED_TONES[selected_tone]["label"],

        "level": selected_level,
        "levelLabel": SUPPORTED_LEVELS[selected_level]["label"],

        "purpose": clean_purpose,
        "audience": clean_audience,

        "originalText": clean_text,
        "humanizedText": rewritten_text,

        "usedFallback": used_fallback,

        "stats": stats,
        "changes": changes,
        "suggestions": suggestions,
        "qualityChecks": quality_checks,
        "humanWritingChecks": human_writing_checks,

        "resultBlocks": _build_result_blocks(
            rewritten_text,
            changes,
            suggestions,
            human_writing_checks,
        ),

        "summary": _build_summary(
            selected_tone,
            selected_level,
            clean_text,
            rewritten_text,
            used_fallback,
        ),

        "safeUseNote": (
            "Use this as a writing improvement draft. Review it before submitting or publishing, "
            "especially for academic, legal, medical, or professional writing."
        ),

        "note": (
            "This tool improves clarity, tone, grammar, readability, and natural writing style. "
            "It does not guarantee bypassing AI detectors."
        ),

        "privacyNote": (
            "Submitted text may be sent to the AI provider for processing. Your app should explain "
            "this clearly in its privacy policy."
        ),
    }


# ============================================================
# Optional aliases for old imports
# ============================================================

def humanize(text, tone="natural"):
    return humanize_text(text=text, tone=tone)


def rewrite_text(text, tone="natural"):
    return humanize_text(text=text, tone=tone)


def improve_text(text, tone="natural"):
    return humanize_text(text=text, tone=tone)