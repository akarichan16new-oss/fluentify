import re
import statistics
from collections import Counter


# ============================================================
# Fluentify AI - AI Text Detector Service
# ============================================================
# Important:
# This is a heuristic AI-writing pattern detector.
# It is NOT a perfect AI detector and should not be used as final proof.
#
# Purpose:
# - Estimate whether text has AI-like writing patterns
# - Give AI score and human score
# - Provide reasons, warnings, and suggestions for the frontend
# ============================================================


DETECTOR_VERSION = "2.1.0"


FORMAL_TRANSITION_MARKERS = [
    "moreover",
    "furthermore",
    "therefore",
    "overall",
    "in conclusion",
    "in summary",
    "as a result",
    "consequently",
    "nevertheless",
    "in addition",
    "on the other hand",
    "for instance",
    "for example",
    "similarly",
    "in contrast",
    "to conclude",
    "to summarise",
    "to summarize",
]


AI_STYLE_PHRASES = [
    "it is important",
    "it is worth noting",
    "it should be noted",
    "plays a crucial role",
    "plays an important role",
    "this highlights",
    "this demonstrates",
    "this suggests that",
    "it can be argued",
    "in today's world",
    "in modern society",
    "a wide range of",
    "various factors",
    "significant impact",
    "essential aspect",
    "valuable insights",
    "enhance the overall",
    "improve the overall",
    "a deeper understanding",
    "a comprehensive approach",
    "from a broader perspective",
    "this essay will",
    "this paper will",
    "this article explores",
]


POLISHED_WORD_MARKERS = [
    "significant",
    "various",
    "enhance",
    "utilize",
    "utilise",
    "demonstrates",
    "facilitate",
    "leverage",
    "optimize",
    "optimise",
    "comprehensive",
    "efficient",
    "effective",
    "crucial",
    "notable",
    "fundamental",
    "essential",
    "beneficial",
    "innovative",
    "robust",
    "seamless",
    "dynamic",
    "transformative",
]


GENERIC_CLAIM_MARKERS = [
    "many people",
    "some people",
    "most people",
    "society",
    "individuals",
    "users can",
    "people can",
    "this can help",
    "this allows",
    "this enables",
    "it provides",
    "it helps to",
    "there are many",
]


ACADEMIC_STRUCTURE_MARKERS = [
    "firstly",
    "secondly",
    "thirdly",
    "finally",
    "introduction",
    "conclusion",
    "background",
    "methodology",
    "discussion",
    "analysis",
]


HUMAN_STYLE_MARKERS = [
    "i think",
    "i feel",
    "in my opinion",
    "honestly",
    "to be honest",
    "maybe",
    "kind of",
    "sort of",
    "a bit",
    "i guess",
    "for me",
    "personally",
    "from my experience",
    "when i",
    "i remember",
    "i noticed",
]


INFORMAL_MARKERS = [
    "yeah",
    "okay",
    "ok",
    "lol",
    "haha",
    "btw",
    "idk",
    "tbh",
    "really",
    "pretty much",
    "a lot",
    "stuff",
    "things",
]


CONTRACTIONS = [
    "i'm",
    "you're",
    "we're",
    "they're",
    "it's",
    "that's",
    "can't",
    "don't",
    "doesn't",
    "didn't",
    "won't",
    "wouldn't",
    "couldn't",
    "shouldn't",
    "isn't",
    "aren't",
    "haven't",
    "hasn't",
    "i've",
    "you've",
    "we've",
    "they've",
    "i'll",
    "you'll",
    "we'll",
    "they'll",
]


PERSONAL_PRONOUNS = [
    "i",
    "me",
    "my",
    "mine",
    "myself",
    "we",
    "us",
    "our",
    "ours",
]


# ============================================================
# Helper functions
# ============================================================

def _clamp(value, minimum=0, maximum=100):
    return max(minimum, min(value, maximum))


def _normalise_text(text):
    """
    Cleans extra whitespace safely.
    """

    return re.sub(r"\s+", " ", str(text).strip())


def _split_sentences(text):
    """
    Splits text into sentence-like parts.
    """

    sentences = re.split(r"[.!?]+", text)
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def _extract_words(text):
    """
    Extracts English-like words and contractions.
    """

    return re.findall(r"\b[a-zA-Z]+(?:'[a-zA-Z]+)?\b", text)


def _count_marker_matches(markers, lower_text):
    matched = []

    for marker in markers:
        pattern = r"(?<!\w)" + re.escape(marker.lower()) + r"(?!\w)"
        matches = re.findall(pattern, lower_text)

        if matches:
            matched.append(marker)

    return matched


def _count_marker_occurrences(markers, lower_text):
    marker_counts = {}

    for marker in markers:
        pattern = r"(?<!\w)" + re.escape(marker.lower()) + r"(?!\w)"
        matches = re.findall(pattern, lower_text)

        if matches:
            marker_counts[marker] = len(matches)

    return marker_counts


def _estimate_syllables(word):
    word = word.lower()
    word = re.sub(r"[^a-z]", "", word)

    if not word:
        return 0

    vowel_groups = re.findall(r"[aeiouy]+", word)
    syllables = len(vowel_groups)

    if word.endswith("e") and syllables > 1:
        syllables -= 1

    return max(syllables, 1)


def _calculate_readability(words, sentence_count):
    """
    Approximate Flesch Reading Ease score.
    Higher score = easier to read.
    Lower score = more complex/formal.
    """

    word_count = len(words)

    if word_count == 0:
        return 0

    syllable_count = sum(_estimate_syllables(word) for word in words)

    return round(
        206.835
        - 1.015 * (word_count / max(sentence_count, 1))
        - 84.6 * (syllable_count / max(word_count, 1)),
        1,
    )


def _sentence_length_stats(sentences):
    lengths = []

    for sentence in sentences:
        words = _extract_words(sentence)
        lengths.append(len(words))

    if not lengths:
        return {
            "min": 0,
            "max": 0,
            "average": 0,
            "median": 0,
            "variation": 0,
            "burstiness": 0,
        }

    average = sum(lengths) / len(lengths)
    variation = statistics.pstdev(lengths) if len(lengths) > 1 else 0
    burstiness = variation / average if average else 0

    return {
        "min": min(lengths),
        "max": max(lengths),
        "average": round(average, 1),
        "median": round(statistics.median(lengths), 1),
        "variation": round(variation, 1),
        "burstiness": round(burstiness, 2),
    }


def _count_repeated_phrases(words, phrase_size=3):
    """
    Finds repeated word phrases.
    Example:
    "this is important ... this is important"
    """

    if len(words) < phrase_size * 2:
        return []

    lowered_words = [word.lower() for word in words]
    phrases = []

    for i in range(len(lowered_words) - phrase_size + 1):
        phrase = " ".join(lowered_words[i: i + phrase_size])
        phrases.append(phrase)

    phrase_counts = Counter(phrases)

    repeated = [
        {"phrase": phrase, "count": count}
        for phrase, count in phrase_counts.items()
        if count > 1
    ]

    repeated.sort(key=lambda item: item["count"], reverse=True)

    return repeated[:5]


def _sentence_starter_repetition(sentences):
    starters = []

    for sentence in sentences:
        words = _extract_words(sentence)

        if len(words) >= 2:
            starter = " ".join(words[:2]).lower()
            starters.append(starter)
        elif len(words) == 1:
            starters.append(words[0].lower())

    starter_counts = Counter(starters)

    repeated = [
        {"starter": starter, "count": count}
        for starter, count in starter_counts.items()
        if count > 1
    ]

    repeated.sort(key=lambda item: item["count"], reverse=True)

    return repeated[:5]


def _detect_passive_voice(text):
    """
    Simple passive voice approximation.
    Example:
    "was created", "is developed", "were designed"
    """

    pattern = r"\b(is|are|was|were|be|been|being)\s+\w+(ed|en)\b"
    matches = re.findall(pattern, text.lower())

    return len(matches)


def _count_personal_pronouns(words):
    lowered_words = [word.lower() for word in words]
    return sum(1 for word in lowered_words if word in PERSONAL_PRONOUNS)


def _count_numbers(text):
    return len(re.findall(r"\b\d+(?:\.\d+)?%?\b", text))


def _count_quotes(text):
    """
    Counts quotation marks without treating contractions like don't or I'm as quotes.
    """

    double_quotes = len(re.findall(r"[\"“”]", text))
    single_quotes = len(re.findall(r"(?<!\w)'|'(?!\w)", text))

    return double_quotes + single_quotes


def _count_emojis(text):
    emoji_pattern = re.compile(
        "["
        "\U0001F300-\U0001F5FF"
        "\U0001F600-\U0001F64F"
        "\U0001F680-\U0001F6FF"
        "\U0001F700-\U0001F77F"
        "\U0001F780-\U0001F7FF"
        "\U0001F800-\U0001F8FF"
        "\U0001F900-\U0001F9FF"
        "\U0001FA00-\U0001FAFF"
        "]+",
        flags=re.UNICODE,
    )

    return len(emoji_pattern.findall(text))


def _language_hint(text):
    letters = re.findall(r"[A-Za-z]", text)
    non_english_chars = re.findall(r"[^A-Za-z0-9\s.,!?;:'\"()\-\n]", text)

    if not letters:
        return "Unknown"

    non_english_ratio = len(non_english_chars) / max(len(text), 1)

    if non_english_ratio > 0.25:
        return "Possibly non-English or mixed-language text"

    return "Mostly English"


def _add_score(score_breakdown, feature, impact, reason):
    score_breakdown.append(
        {
            "feature": feature,
            "impact": impact,
            "reason": reason,
        }
    )


def _create_result_summary(label, score, confidence):
    return (
        f"{label}. The estimated AI-writing score is {score}%. "
        f"Confidence level: {confidence}."
    )


def _short_text_result(word_count, sentence_count, paragraph_count):
    return {
        "status": "success",
        "detectorVersion": DETECTOR_VERSION,
        "detectorType": "heuristic-pattern-detector",

        "label": "Text too short to analyse",
        "aiScore": 0,
        "humanScore": 0,
        "confidence": "Low",
        "riskLevel": "Low",

        "summary": "The text is too short to give a useful AI-writing estimate.",

        "wordCount": word_count,
        "sentenceCount": sentence_count,
        "paragraphCount": paragraph_count,

        "averageSentenceLength": 0,
        "sentenceLengthStats": {
            "min": 0,
            "max": 0,
            "average": 0,
            "median": 0,
            "variation": 0,
            "burstiness": 0,
        },

        "vocabularyRatio": 0,
        "readabilityScore": 0,
        "punctuationDensity": 0,
        "uppercaseRatio": 0,

        "passiveVoiceCount": 0,
        "personalPronounCount": 0,
        "numberCount": 0,
        "quoteCount": 0,
        "emojiCount": 0,

        "questionCount": 0,
        "exclamationCount": 0,

        "languageHint": "Unknown",

        "matchedMarkers": {
            "formalTransitions": [],
            "aiStylePhrases": [],
            "polishedWords": [],
            "genericClaims": [],
            "academicStructure": [],
            "humanStyleMarkers": [],
            "informalMarkers": [],
            "contractions": [],
        },

        "markerOccurrences": {
            "formalTransitions": {},
            "aiStylePhrases": {},
            "polishedWords": {},
            "genericClaims": {},
            "academicStructure": {},
            "humanStyleMarkers": {},
            "informalMarkers": {},
            "contractions": {},
        },

        "repeatedPhrases": {
            "threeWordPhrases": [],
            "fourWordPhrases": [],
        },

        "repeatedSentenceStarters": [],

        "scoreBreakdown": [
            {
                "feature": "Very short text",
                "impact": 0,
                "reason": "Very short text cannot be analysed reliably.",
            }
        ],
        "positiveEvidenceCount": 0,
        "negativeEvidenceCount": 0,

        "reasons": [
            "Please enter a longer text for a more useful analysis."
        ],
        "warnings": [
            "Very short text cannot be analysed reliably."
        ],
        "suggestions": [
            "Use at least one full paragraph for better results."
        ],

        "disclaimer": (
            "AI detection is not always accurate. This result is only an estimate "
            "based on writing patterns and should not be used as final proof of authorship."
        ),
    }


# ============================================================
# Main detector function
# ============================================================

def detect_ai_text(text):
    """
    Advanced heuristic AI-text detector.

    Returns:
        dict: detailed detection result for frontend/API use.
    """

    if text is None:
        return {
            "status": "error",
            "error": "No text was provided.",
        }

    original_text = str(text)
    clean_text = _normalise_text(text)

    if not clean_text:
        return {
            "status": "error",
            "error": "Please enter some text first.",
        }

    words = _extract_words(clean_text)
    sentences = _split_sentences(clean_text)

    word_count = len(words)
    sentence_count = max(len(sentences), 1)
    paragraph_count = len([p for p in original_text.split("\n") if p.strip()])

    # Very short text cannot be analysed properly
    if word_count < 3:
        return _short_text_result(
            word_count=word_count,
            sentence_count=sentence_count,
            paragraph_count=paragraph_count,
        )

    lower_text = clean_text.lower()

    sentence_stats = _sentence_length_stats(sentences)
    average_sentence_length = sentence_stats["average"]

    unique_words = set(word.lower() for word in words)
    vocabulary_ratio = round(len(unique_words) / max(word_count, 1), 3)

    readability_score = _calculate_readability(words, sentence_count)

    formal_markers = _count_marker_matches(FORMAL_TRANSITION_MARKERS, lower_text)
    ai_phrases = _count_marker_matches(AI_STYLE_PHRASES, lower_text)
    polished_words = _count_marker_matches(POLISHED_WORD_MARKERS, lower_text)
    generic_claims = _count_marker_matches(GENERIC_CLAIM_MARKERS, lower_text)
    academic_structure = _count_marker_matches(ACADEMIC_STRUCTURE_MARKERS, lower_text)

    human_markers = _count_marker_matches(HUMAN_STYLE_MARKERS, lower_text)
    informal_markers = _count_marker_matches(INFORMAL_MARKERS, lower_text)
    contractions = _count_marker_matches(CONTRACTIONS, lower_text)

    marker_occurrences = {
        "formalTransitions": _count_marker_occurrences(FORMAL_TRANSITION_MARKERS, lower_text),
        "aiStylePhrases": _count_marker_occurrences(AI_STYLE_PHRASES, lower_text),
        "polishedWords": _count_marker_occurrences(POLISHED_WORD_MARKERS, lower_text),
        "genericClaims": _count_marker_occurrences(GENERIC_CLAIM_MARKERS, lower_text),
        "academicStructure": _count_marker_occurrences(ACADEMIC_STRUCTURE_MARKERS, lower_text),
        "humanStyleMarkers": _count_marker_occurrences(HUMAN_STYLE_MARKERS, lower_text),
        "informalMarkers": _count_marker_occurrences(INFORMAL_MARKERS, lower_text),
        "contractions": _count_marker_occurrences(CONTRACTIONS, lower_text),
    }

    repeated_three_word_phrases = _count_repeated_phrases(words, phrase_size=3)
    repeated_four_word_phrases = _count_repeated_phrases(words, phrase_size=4)
    repeated_sentence_starters = _sentence_starter_repetition(sentences)

    comma_count = clean_text.count(",")
    punctuation_count = len(re.findall(r"[.!?,;:]", clean_text))
    punctuation_density = round(punctuation_count / max(word_count, 1), 3)

    question_count = clean_text.count("?")
    exclamation_count = clean_text.count("!")

    uppercase_words = [
        word for word in words if word.isupper() and len(word) > 1
    ]
    uppercase_ratio = round(len(uppercase_words) / max(word_count, 1), 3)

    bullet_count = len(
        re.findall(r"^\s*[-*•]\s+", original_text, flags=re.MULTILINE)
    )
    numbered_list_count = len(
        re.findall(r"^\s*\d+[.)]\s+", original_text, flags=re.MULTILINE)
    )

    passive_voice_count = _detect_passive_voice(clean_text)
    personal_pronoun_count = _count_personal_pronouns(words)
    number_count = _count_numbers(clean_text)
    quote_count = _count_quotes(clean_text)
    emoji_count = _count_emojis(clean_text)
    detected_language_hint = _language_hint(clean_text)

    score = 24
    score_breakdown = []
    reasons = []
    warnings = []

    # --------------------------------------------------------
    # Feature 1: Short text reliability warning
    # --------------------------------------------------------
    if word_count < 30:
        warning = "The text is quite short, so the result is less reliable."
        warnings.append(warning)
        reasons.append(warning)
        _add_score(score_breakdown, "Short text warning", 0, warning)

    # --------------------------------------------------------
    # Feature 2: Formal transition markers
    # --------------------------------------------------------
    if formal_markers:
        impact = min(len(formal_markers) * 5, 20)
        score += impact

        reason = (
            "The text uses formal transition phrases such as "
            f"{', '.join(formal_markers[:4])}."
        )

        reasons.append(reason)
        _add_score(score_breakdown, "Formal transitions", impact, reason)

    # --------------------------------------------------------
    # Feature 3: Common AI-style phrases
    # --------------------------------------------------------
    if ai_phrases:
        impact = min(len(ai_phrases) * 7, 24)
        score += impact

        reason = (
            "The text contains polished AI-style phrases such as "
            f"{', '.join(ai_phrases[:4])}."
        )

        reasons.append(reason)
        _add_score(score_breakdown, "AI-style phrasing", impact, reason)

    # --------------------------------------------------------
    # Feature 4: Polished vocabulary
    # --------------------------------------------------------
    if polished_words:
        impact = min(len(polished_words) * 4, 18)
        score += impact

        reason = (
            "The text uses polished or academic vocabulary such as "
            f"{', '.join(polished_words[:5])}."
        )

        reasons.append(reason)
        _add_score(score_breakdown, "Polished vocabulary", impact, reason)

    # --------------------------------------------------------
    # Feature 5: Generic claims
    # --------------------------------------------------------
    if generic_claims:
        impact = min(len(generic_claims) * 4, 12)
        score += impact

        reason = (
            "The text includes broad or generic claims such as "
            f"{', '.join(generic_claims[:4])}."
        )

        reasons.append(reason)
        _add_score(score_breakdown, "Generic claims", impact, reason)

    # --------------------------------------------------------
    # Feature 6: Academic structure
    # --------------------------------------------------------
    if academic_structure:
        impact = min(len(academic_structure) * 3, 9)
        score += impact

        reason = (
            "The text follows an academic-style structure using terms such as "
            f"{', '.join(academic_structure[:4])}."
        )

        reasons.append(reason)
        _add_score(score_breakdown, "Academic structure", impact, reason)

    # --------------------------------------------------------
    # Feature 7: Sentence length
    # --------------------------------------------------------
    if average_sentence_length > 30:
        impact = 18
        score += impact

        reason = "The average sentence length is very high, which can look formal or AI-like."
        reasons.append(reason)
        _add_score(score_breakdown, "Very long sentences", impact, reason)

    elif average_sentence_length > 22:
        impact = 11
        score += impact

        reason = "The sentences are moderately long and structured."
        reasons.append(reason)
        _add_score(score_breakdown, "Moderately long sentences", impact, reason)

    elif average_sentence_length < 8 and word_count > 40:
        impact = -5
        score += impact

        reason = "The sentences are short and varied, which can feel more natural."
        reasons.append(reason)
        _add_score(score_breakdown, "Short natural sentences", impact, reason)

    # --------------------------------------------------------
    # Feature 8: Sentence variation / burstiness
    # --------------------------------------------------------
    if sentence_count >= 4:
        if sentence_stats["variation"] < 3.5 and average_sentence_length > 12:
            impact = 9
            score += impact

            reason = "The sentence lengths are very consistent, which may suggest generated writing."
            reasons.append(reason)
            _add_score(score_breakdown, "Low sentence variation", impact, reason)

        elif sentence_stats["variation"] > 10:
            impact = -5
            score += impact

            reason = "The sentence lengths vary naturally."
            reasons.append(reason)
            _add_score(score_breakdown, "Natural sentence variation", impact, reason)

    # --------------------------------------------------------
    # Feature 9: Text length
    # --------------------------------------------------------
    if word_count > 250:
        impact = 12
        score += impact

        reason = "The text is long enough to show repeated writing patterns."
        reasons.append(reason)
        _add_score(score_breakdown, "Long text", impact, reason)

    elif word_count > 120:
        impact = 7
        score += impact

        reason = "The text has enough length for writing-pattern analysis."
        reasons.append(reason)
        _add_score(score_breakdown, "Analysable length", impact, reason)

    # --------------------------------------------------------
    # Feature 10: Vocabulary variety
    # --------------------------------------------------------
    if word_count > 80 and vocabulary_ratio < 0.40:
        impact = 9
        score += impact

        reason = "The vocabulary variety is low, so some wording may be repetitive."
        reasons.append(reason)
        _add_score(score_breakdown, "Low vocabulary variety", impact, reason)

    elif word_count > 80 and vocabulary_ratio > 0.72:
        impact = -4
        score += impact

        reason = "The text has relatively high vocabulary variety."
        reasons.append(reason)
        _add_score(score_breakdown, "High vocabulary variety", impact, reason)

    # --------------------------------------------------------
    # Feature 11: Repeated phrases
    # --------------------------------------------------------
    repeated_phrase_count = (
        len(repeated_three_word_phrases)
        + len(repeated_four_word_phrases)
    )

    if repeated_phrase_count:
        impact = min(repeated_phrase_count * 3, 12)
        score += impact

        reason = "The text contains repeated phrase patterns."
        reasons.append(reason)
        _add_score(score_breakdown, "Repeated phrases", impact, reason)

    # --------------------------------------------------------
    # Feature 12: Repeated sentence starters
    # --------------------------------------------------------
    if repeated_sentence_starters and sentence_count >= 4:
        impact = min(len(repeated_sentence_starters) * 4, 12)
        score += impact

        reason = "Several sentences start in a similar way, which can make the writing look generated."
        reasons.append(reason)
        _add_score(score_breakdown, "Repeated sentence starters", impact, reason)

    # --------------------------------------------------------
    # Feature 13: Controlled punctuation
    # --------------------------------------------------------
    if punctuation_count > 0:
        comma_ratio = comma_count / punctuation_count

        if comma_ratio > 0.45 and word_count > 60:
            impact = 5
            score += impact

            reason = "The punctuation pattern looks controlled and formal."
            reasons.append(reason)
            _add_score(score_breakdown, "Formal punctuation", impact, reason)

    # --------------------------------------------------------
    # Feature 14: Structured formatting
    # --------------------------------------------------------
    if paragraph_count >= 3 and word_count > 120:
        impact = 5
        score += impact

        reason = "The text is organised into multiple clean paragraphs."
        reasons.append(reason)
        _add_score(score_breakdown, "Structured paragraphs", impact, reason)

    if bullet_count + numbered_list_count >= 3:
        impact = 4
        score += impact

        reason = "The text uses a clean list structure."
        reasons.append(reason)
        _add_score(score_breakdown, "List structure", impact, reason)

    # --------------------------------------------------------
    # Feature 15: Readability
    # --------------------------------------------------------
    if word_count > 80:
        if readability_score < 35:
            impact = 7
            score += impact

            reason = "The readability score is low, meaning the writing is complex and formal."
            reasons.append(reason)
            _add_score(score_breakdown, "Complex readability", impact, reason)

        elif readability_score > 70:
            impact = -4
            score += impact

            reason = "The readability score is high, meaning the writing is easier and more natural."
            reasons.append(reason)
            _add_score(score_breakdown, "Easy readability", impact, reason)

    # --------------------------------------------------------
    # Feature 16: Passive voice
    # --------------------------------------------------------
    if passive_voice_count >= 3 and word_count > 80:
        impact = min(passive_voice_count * 2, 10)
        score += impact

        reason = "The text uses several passive-voice constructions, which can sound formal."
        reasons.append(reason)
        _add_score(score_breakdown, "Passive voice", impact, reason)

    # --------------------------------------------------------
    # Human-style signals reduce score
    # --------------------------------------------------------
    if human_markers:
        impact = -min(len(human_markers) * 4, 14)
        score += impact

        reason = (
            "The text includes personal or conversational phrases such as "
            f"{', '.join(human_markers[:4])}."
        )

        reasons.append(reason)
        _add_score(score_breakdown, "Human-style phrases", impact, reason)

    if informal_markers:
        impact = -min(len(informal_markers) * 3, 9)
        score += impact

        reason = (
            "The text includes informal language such as "
            f"{', '.join(informal_markers[:4])}."
        )

        reasons.append(reason)
        _add_score(score_breakdown, "Informal wording", impact, reason)

    if contractions:
        impact = -min(len(contractions) * 3, 10)
        score += impact

        reason = (
            "The text uses contractions such as "
            f"{', '.join(contractions[:4])}, which can sound more conversational."
        )

        reasons.append(reason)
        _add_score(score_breakdown, "Contractions", impact, reason)

    if personal_pronoun_count >= 4:
        impact = -6
        score += impact

        reason = "The text uses personal pronouns, which can make it sound more human or experience-based."
        reasons.append(reason)
        _add_score(score_breakdown, "Personal pronouns", impact, reason)

    elif personal_pronoun_count == 0 and word_count > 120:
        impact = 4
        score += impact

        reason = "The text has little personal voice, which can make it sound more generic."
        reasons.append(reason)
        _add_score(score_breakdown, "Low personal voice", impact, reason)

    if emoji_count > 0:
        impact = -5
        score += impact

        reason = "The text contains emoji, which often appears in casual human writing."
        reasons.append(reason)
        _add_score(score_breakdown, "Emoji/casual signal", impact, reason)

    if question_count + exclamation_count >= 2 and word_count > 30:
        impact = -3
        score += impact

        reason = "The text uses questions or exclamations, which can make it feel more conversational."
        reasons.append(reason)
        _add_score(score_breakdown, "Conversational punctuation", impact, reason)

    if number_count >= 2 and word_count > 60:
        impact = -3
        score += impact

        reason = "The text includes specific numbers, which can make it feel more evidence-based."
        reasons.append(reason)
        _add_score(score_breakdown, "Specific details", impact, reason)

    if quote_count >= 2 and word_count > 60:
        impact = -2
        score += impact

        reason = "The text includes quoted material, which can add a more specific writing style."
        reasons.append(reason)
        _add_score(score_breakdown, "Quoted material", impact, reason)

    # --------------------------------------------------------
    # Final score
    # --------------------------------------------------------
    score = round(_clamp(score, 5, 95))
    human_score = 100 - score

    # --------------------------------------------------------
    # Label
    # --------------------------------------------------------
    if score >= 80:
        label = "Highly likely AI-written"
    elif score >= 64:
        label = "Likely AI-written"
    elif score >= 43:
        label = "Unclear / mixed writing style"
    else:
        label = "Likely human-written"

    # --------------------------------------------------------
    # Evidence counts
    # --------------------------------------------------------
    positive_evidence_count = len(
        [item for item in score_breakdown if item["impact"] > 0]
    )

    negative_evidence_count = len(
        [item for item in score_breakdown if item["impact"] < 0]
    )

    # --------------------------------------------------------
    # Confidence
    # --------------------------------------------------------
    if word_count < 30:
        confidence = "Low"
    elif 43 <= score <= 64:
        confidence = "Low"
    elif word_count >= 120 and positive_evidence_count >= 5:
        confidence = "High"
    elif word_count >= 80 and positive_evidence_count >= 3:
        confidence = "Medium"
    else:
        confidence = "Medium"

    # --------------------------------------------------------
    # Risk level for UI badge
    # --------------------------------------------------------
    if score >= 75:
        risk_level = "High"
    elif score >= 55:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # --------------------------------------------------------
    # Suggestions
    # --------------------------------------------------------
    suggestions = []

    if score >= 65:
        suggestions.extend(
            [
                "Add personal examples or real experiences.",
                "Use more natural sentence variation.",
                "Avoid too many formal transition phrases.",
                "Reduce repeated polished phrases.",
                "Replace generic statements with specific details.",
            ]
        )
    elif 43 <= score < 65:
        suggestions.extend(
            [
                "The result is mixed, so review the text manually.",
                "Check whether the text sounds too formal, too generic, or too polished.",
                "Add clearer personal voice if the writing is meant to sound human.",
            ]
        )
    else:
        suggestions.extend(
            [
                "The text appears more natural, but this is still only an estimate.",
                "For important cases, use human review instead of relying only on the score.",
            ]
        )

    if detected_language_hint != "Mostly English":
        warnings.append(
            "This detector is mainly designed for English text, so results may be less accurate."
        )

    if not reasons:
        reasons.append(
            "The text does not strongly match common AI-style writing patterns."
        )

    return {
        "status": "success",
        "detectorVersion": DETECTOR_VERSION,
        "detectorType": "heuristic-pattern-detector",

        "label": label,
        "aiScore": score,
        "humanScore": human_score,
        "confidence": confidence,
        "riskLevel": risk_level,

        "summary": _create_result_summary(label, score, confidence),

        "wordCount": word_count,
        "sentenceCount": sentence_count,
        "paragraphCount": paragraph_count,

        "averageSentenceLength": average_sentence_length,
        "sentenceLengthStats": sentence_stats,

        "vocabularyRatio": vocabulary_ratio,
        "readabilityScore": readability_score,
        "punctuationDensity": punctuation_density,
        "uppercaseRatio": uppercase_ratio,

        "passiveVoiceCount": passive_voice_count,
        "personalPronounCount": personal_pronoun_count,
        "numberCount": number_count,
        "quoteCount": quote_count,
        "emojiCount": emoji_count,

        "questionCount": question_count,
        "exclamationCount": exclamation_count,

        "languageHint": detected_language_hint,

        "matchedMarkers": {
            "formalTransitions": formal_markers,
            "aiStylePhrases": ai_phrases,
            "polishedWords": polished_words,
            "genericClaims": generic_claims,
            "academicStructure": academic_structure,
            "humanStyleMarkers": human_markers,
            "informalMarkers": informal_markers,
            "contractions": contractions,
        },

        "markerOccurrences": marker_occurrences,

        "repeatedPhrases": {
            "threeWordPhrases": repeated_three_word_phrases,
            "fourWordPhrases": repeated_four_word_phrases,
        },

        "repeatedSentenceStarters": repeated_sentence_starters,

        "scoreBreakdown": score_breakdown,
        "positiveEvidenceCount": positive_evidence_count,
        "negativeEvidenceCount": negative_evidence_count,

        "reasons": reasons,
        "warnings": warnings,
        "suggestions": suggestions,

        "disclaimer": (
            "AI detection is not always accurate. This result is only an estimate "
            "based on writing patterns and should not be used as final proof of authorship."
        ),
    }


# Optional alias if your old route still imports detect_text
def detect_text(text):
    return detect_ai_text(text)