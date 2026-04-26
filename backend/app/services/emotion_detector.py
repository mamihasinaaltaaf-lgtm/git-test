"""Layer 1c: Emotion detection — excitement, shock, humor, anger, inspiration."""

import re

# Emotion keyword dictionaries with intensity weights
EMOTION_LEXICON: dict[str, dict[str, float]] = {
    "excitement": {
        "amazing": 0.8, "incredible": 0.9, "awesome": 0.7, "insane": 0.9,
        "crazy": 0.7, "unbelievable": 0.9, "mind-blowing": 1.0, "wow": 0.8,
        "explosive": 0.8, "electrifying": 0.9, "thrilling": 0.8,
        "million": 0.6, "breakthrough": 0.7, "transformed": 0.7,
    },
    "shock": {
        "shocking": 0.9, "unexpected": 0.7, "surprised": 0.6, "plot twist": 0.9,
        "revealed": 0.6, "secret": 0.7, "truth": 0.5, "exposed": 0.8,
        "nobody knows": 0.8, "hidden": 0.6, "discovered": 0.6,
        "what if": 0.5, "imagine": 0.4,
    },
    "humor": {
        "funny": 0.7, "hilarious": 0.9, "laugh": 0.6, "joke": 0.5,
        "comedy": 0.6, "ridiculous": 0.6, "lol": 0.5, "haha": 0.5,
        "absurd": 0.6, "ironic": 0.5,
    },
    "anger": {
        "angry": 0.8, "furious": 0.9, "outraged": 0.9, "disgusting": 0.8,
        "unacceptable": 0.7, "wrong": 0.5, "terrible": 0.7, "worst": 0.8,
        "scam": 0.8, "lied": 0.7, "betrayed": 0.8,
    },
    "inspiration": {
        "inspire": 0.7, "dream": 0.5, "believe": 0.5, "possible": 0.5,
        "overcome": 0.7, "achieve": 0.6, "success": 0.6, "transform": 0.7,
        "changed": 0.5, "journey": 0.5, "never give up": 0.8,
        "rebuilt": 0.7, "from zero": 0.6, "everything": 0.4,
    },
}

# Patterns that amplify emotion intensity
AMPLIFIER_PATTERNS = [
    (r"\b(extremely|incredibly|absolutely|totally|completely)\b", 1.3),
    (r"!!+", 1.2),
    (r"\?\?+", 1.1),
    (r"[A-Z]{3,}", 1.15),  # ALL CAPS words
    (r"\b(never|always|every|nobody|everyone)\b", 1.1),
]


def detect_emotions(text: str) -> dict:
    """Detect emotions and their intensities in text.

    Returns:
        {
            "primary_emotion": str,
            "primary_intensity": float,
            "emotions": {"excitement": 0.7, "shock": 0.3, ...},
            "amplifier_boost": float,
        }
    """
    text_lower = text.lower()
    emotion_scores: dict[str, float] = {}

    for emotion, keywords in EMOTION_LEXICON.items():
        score = 0.0
        matches = 0
        for keyword, weight in keywords.items():
            if keyword in text_lower:
                score += weight
                matches += 1
        if matches > 0:
            emotion_scores[emotion] = round(score / max(matches, 1), 4)

    # Apply amplifiers
    amplifier_boost = 1.0
    for pattern, boost in AMPLIFIER_PATTERNS:
        if re.search(pattern, text):
            amplifier_boost *= boost

    for emotion in emotion_scores:
        emotion_scores[emotion] = round(
            min(emotion_scores[emotion] * amplifier_boost, 1.0), 4
        )

    if emotion_scores:
        primary_emotion = max(emotion_scores, key=emotion_scores.get)  # type: ignore[arg-type]
        primary_intensity = emotion_scores[primary_emotion]
    else:
        primary_emotion = "neutral"
        primary_intensity = 0.0

    return {
        "primary_emotion": primary_emotion,
        "primary_intensity": round(primary_intensity, 4),
        "emotions": emotion_scores,
        "amplifier_boost": round(amplifier_boost, 4),
    }


def compute_emotional_spike(
    current_segment: dict, previous_segments: list[dict]
) -> float:
    """Compute emotional spike relative to surrounding segments.

    A spike means the current segment has significantly higher emotion
    intensity compared to the recent average.
    """
    current_intensity = current_segment.get("primary_intensity", 0.0)

    if not previous_segments:
        return min(current_intensity * 1.5, 1.0)

    avg_intensity = sum(
        s.get("primary_intensity", 0.0) for s in previous_segments
    ) / len(previous_segments)

    if avg_intensity == 0:
        return min(current_intensity * 1.5, 1.0)

    spike = (current_intensity - avg_intensity) / max(avg_intensity, 0.1)
    return round(max(min(spike, 1.0), 0.0), 4)
