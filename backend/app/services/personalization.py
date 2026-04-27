"""Personalization Engine — adapts content to user niche and audience."""

import json
import logging

from sqlalchemy.orm import Session

from app.models.user import User, UserPreferences

logger = logging.getLogger(__name__)

# Niche-specific audience psychology profiles
NICHE_PROFILES = {
    "business": {
        "motivations": ["wealth", "status", "freedom", "impact"],
        "pain_points": ["competition", "cash flow", "scaling", "time"],
        "preferred_hooks": ["statistic", "bold_claim", "story_opener"],
        "tone": "authoritative",
        "optimal_duration": 45,
        "hashtag_boost": ["#entrepreneur", "#business", "#startup", "#ceo"],
    },
    "fitness": {
        "motivations": ["appearance", "health", "strength", "discipline"],
        "pain_points": ["plateaus", "motivation", "time", "injuries"],
        "preferred_hooks": ["bold_claim", "question", "controversy"],
        "tone": "energetic",
        "optimal_duration": 30,
        "hashtag_boost": ["#fitness", "#gym", "#workout", "#gains"],
    },
    "motivation": {
        "motivations": ["purpose", "growth", "success", "legacy"],
        "pain_points": ["fear", "doubt", "procrastination", "comparison"],
        "preferred_hooks": ["story_opener", "question", "bold_claim"],
        "tone": "inspirational",
        "optimal_duration": 45,
        "hashtag_boost": ["#motivation", "#mindset", "#success", "#grind"],
    },
    "technology": {
        "motivations": ["innovation", "efficiency", "knowledge", "early adoption"],
        "pain_points": ["complexity", "cost", "learning curve", "obsolescence"],
        "preferred_hooks": ["statistic", "question", "bold_claim"],
        "tone": "informative",
        "optimal_duration": 40,
        "hashtag_boost": ["#tech", "#ai", "#coding", "#innovation"],
    },
    "education": {
        "motivations": ["knowledge", "career", "skill building", "curiosity"],
        "pain_points": ["boredom", "overwhelm", "relevance", "cost"],
        "preferred_hooks": ["question", "statistic", "story_opener"],
        "tone": "engaging",
        "optimal_duration": 50,
        "hashtag_boost": ["#education", "#learning", "#study", "#knowledge"],
    },
    "finance": {
        "motivations": ["wealth", "security", "independence", "passive income"],
        "pain_points": ["risk", "complexity", "scams", "market volatility"],
        "preferred_hooks": ["statistic", "controversy", "bold_claim"],
        "tone": "trustworthy",
        "optimal_duration": 45,
        "hashtag_boost": ["#finance", "#investing", "#money", "#wealth"],
    },
}

DEFAULT_PROFILE = {
    "motivations": ["growth", "knowledge", "entertainment"],
    "pain_points": ["time", "information overload"],
    "preferred_hooks": ["question", "bold_claim"],
    "tone": "conversational",
    "optimal_duration": 30,
    "hashtag_boost": [],
}


def get_niche_profile(niche: str | None) -> dict:
    """Get audience psychology profile for a niche."""
    if niche and niche.lower() in NICHE_PROFILES:
        return NICHE_PROFILES[niche.lower()]
    return DEFAULT_PROFILE.copy()


def get_user_personalization(db: Session, user_id: int) -> dict:
    """Get complete personalization config for a user."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"niche_profile": DEFAULT_PROFILE, "preferences": {}}

    prefs = user.preferences
    niche = prefs.niche if prefs else None
    profile = get_niche_profile(niche)

    personalization = {
        "niche": niche,
        "niche_profile": profile,
        "preferences": {},
    }

    if prefs:
        personalization["preferences"] = {
            "audience_type": prefs.audience_type,
            "tone": prefs.tone or profile["tone"],
            "preferred_platforms": (
                json.loads(prefs.preferred_platforms)
                if prefs.preferred_platforms
                else ["tiktok", "instagram_reels", "youtube_shorts"]
            ),
            "preferred_clip_duration": prefs.preferred_clip_duration or profile["optimal_duration"],
            "hook_style": prefs.hook_style,
            "brand_keywords": (
                json.loads(prefs.brand_keywords) if prefs.brand_keywords else []
            ),
        }

    return personalization


def adapt_virality_weights(
    base_weights: dict[str, float],
    niche: str | None,
) -> dict[str, float]:
    """Adjust virality weights based on niche psychology."""
    get_niche_profile(niche)
    weights = base_weights.copy()

    # Niches that value emotional content get higher emotion weight
    emotional_niches = {"motivation", "fitness"}
    if niche and niche.lower() in emotional_niches:
        weights["emotional_spike"] *= 1.15
        weights["pacing"] *= 0.9

    # Data-driven niches value curiosity gaps more
    analytical_niches = {"business", "finance", "technology"}
    if niche and niche.lower() in analytical_niches:
        weights["curiosity_gap"] *= 1.15
        weights["emotional_spike"] *= 0.9

    # Educational content needs higher retention
    educational_niches = {"education", "technology"}
    if niche and niche.lower() in educational_niches:
        weights["retention_probability"] *= 1.15
        weights["pacing"] *= 1.1

    # Normalize
    total = sum(weights.values())
    if total > 0:
        weights = {k: round(v / total, 4) for k, v in weights.items()}

    return weights


def get_preferred_hook_styles(
    niche: str | None, user_hook_style: str | None = None
) -> list[str]:
    """Get ordered list of preferred hook styles for the user."""
    if user_hook_style:
        styles = [user_hook_style]
    else:
        profile = get_niche_profile(niche)
        styles = profile["preferred_hooks"]

    # Ensure we always have at least 3 styles
    all_styles = ["question", "bold_claim", "story_opener", "statistic", "controversy"]
    for style in all_styles:
        if style not in styles:
            styles.append(style)

    return styles


def get_niche_hashtags(niche: str | None) -> list[str]:
    """Get niche-specific hashtag boosts."""
    profile = get_niche_profile(niche)
    return profile.get("hashtag_boost", [])


def update_user_preferences(
    db: Session,
    user_id: int,
    preferences: dict,
) -> UserPreferences:
    """Update user personalization preferences."""
    user_prefs = (
        db.query(UserPreferences)
        .filter(UserPreferences.user_id == user_id)
        .first()
    )

    if not user_prefs:
        user_prefs = UserPreferences(user_id=user_id)
        db.add(user_prefs)

    if "niche" in preferences:
        user_prefs.niche = preferences["niche"]
    if "audience_type" in preferences:
        user_prefs.audience_type = preferences["audience_type"]
    if "tone" in preferences:
        user_prefs.tone = preferences["tone"]
    if "preferred_platforms" in preferences:
        user_prefs.preferred_platforms = json.dumps(preferences["preferred_platforms"])
    if "preferred_clip_duration" in preferences:
        user_prefs.preferred_clip_duration = preferences["preferred_clip_duration"]
    if "hook_style" in preferences:
        user_prefs.hook_style = preferences["hook_style"]
    if "brand_keywords" in preferences:
        user_prefs.brand_keywords = json.dumps(preferences["brand_keywords"])

    db.commit()
    db.refresh(user_prefs)
    return user_prefs
