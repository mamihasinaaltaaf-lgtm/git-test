"""Layer 1b: NLP analysis — topics, keywords, sentiment."""

import json
import logging
import re
from collections import Counter

logger = logging.getLogger(__name__)


def analyze_sentiment(text: str) -> float:
    """Analyze sentiment of text. Returns score from -1.0 to 1.0."""
    try:
        from textblob import TextBlob

        blob = TextBlob(text)
        return round(blob.sentiment.polarity, 4)
    except ImportError:
        return _rule_based_sentiment(text)


def _rule_based_sentiment(text: str) -> float:
    """Rule-based fallback sentiment analysis."""
    positive_words = {
        "amazing", "incredible", "love", "great", "awesome", "fantastic",
        "wonderful", "excellent", "best", "happy", "success", "win",
        "powerful", "breakthrough", "transform", "changed", "million",
    }
    negative_words = {
        "wrong", "bad", "terrible", "hate", "worst", "fail", "losing",
        "lost", "fear", "struggle", "problem", "difficult", "never",
        "afraid", "zero", "nothing", "impossible",
    }
    words = set(text.lower().split())
    pos = len(words & positive_words)
    neg = len(words & negative_words)
    total = pos + neg
    if total == 0:
        return 0.0
    return round((pos - neg) / total, 4)


def extract_keywords(text: str, top_n: int = 10) -> list[str]:
    """Extract top keywords from text using TF-based scoring."""
    stop_words = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "shall", "can", "need", "dare", "ought",
        "used", "to", "of", "in", "for", "on", "with", "at", "by", "from",
        "as", "into", "through", "during", "before", "after", "above", "below",
        "between", "out", "off", "over", "under", "again", "further", "then",
        "once", "here", "there", "when", "where", "why", "how", "all", "both",
        "each", "few", "more", "most", "other", "some", "such", "no", "nor",
        "not", "only", "own", "same", "so", "than", "too", "very", "just",
        "don", "now", "and", "but", "or", "if", "that", "this", "it", "i",
        "me", "my", "you", "your", "he", "she", "we", "they", "them", "what",
        "which", "who", "whom", "about", "up",
    }
    words = re.findall(r"\b[a-z]{3,}\b", text.lower())
    filtered = [w for w in words if w not in stop_words]
    counter = Counter(filtered)
    return [word for word, _ in counter.most_common(top_n)]


def extract_topics(text: str) -> list[str]:
    """Extract high-level topics from text."""
    topic_patterns = {
        "business": ["business", "money", "revenue", "startup", "company", "market", "profit"],
        "fitness": ["fitness", "workout", "exercise", "gym", "muscle", "weight", "health"],
        "motivation": ["motivation", "inspire", "goal", "dream", "success", "mindset", "growth"],
        "technology": ["tech", "ai", "software", "code", "digital", "app", "data"],
        "education": ["learn", "study", "school", "teach", "knowledge", "course", "skill"],
        "entertainment": ["fun", "funny", "comedy", "laugh", "joke", "entertain", "game"],
        "lifestyle": ["life", "daily", "routine", "habit", "lifestyle", "living", "home"],
        "finance": ["invest", "stock", "crypto", "trading", "wealth", "financial", "saving"],
        "marketing": ["marketing", "brand", "audience", "content", "social", "viral", "engagement"],
        "relationships": ["relationship", "love", "dating", "partner", "family", "friend"],
    }
    text_lower = text.lower()
    scores: dict[str, int] = {}
    for topic, keywords in topic_patterns.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > 0:
            scores[topic] = score

    sorted_topics = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [t[0] for t in sorted_topics[:3]]


def analyze_segment(text: str) -> dict:
    """Full NLP analysis for a segment."""
    return {
        "sentiment": analyze_sentiment(text),
        "keywords": extract_keywords(text, top_n=5),
        "topics": extract_topics(text),
    }


def analyze_segments(segments: list[dict]) -> list[dict]:
    """Analyze all transcript segments."""
    results = []
    for seg in segments:
        analysis = analyze_segment(seg["text"])
        results.append({
            "start": seg["start"],
            "end": seg["end"],
            "text": seg["text"],
            **analysis,
        })
    return results


def compute_segment_nlp(text: str) -> dict:
    """Compute NLP features for storage in VideoSegment."""
    analysis = analyze_segment(text)
    return {
        "sentiment_score": analysis["sentiment"],
        "keywords": json.dumps(analysis["keywords"]),
        "topics": json.dumps(analysis["topics"]),
    }
