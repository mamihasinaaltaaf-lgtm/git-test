"""Layer 3: Content Generation — hooks, titles, captions, hashtags."""

import json
import logging

from app.config import settings

logger = logging.getLogger(__name__)


HOOK_TEMPLATES = {
    "question": [
        "What if I told you {topic}?",
        "Have you ever wondered why {topic}?",
        "Did you know that {key_insight}?",
        "Why do {audience} keep getting {topic} wrong?",
    ],
    "bold_claim": [
        "This {topic} strategy changed everything.",
        "{key_insight} — and nobody is talking about it.",
        "90% of people don't know this about {topic}.",
        "The {topic} hack that millionaires use.",
    ],
    "story_opener": [
        "I lost everything because of {topic}. Here's what happened next.",
        "6 months ago I had zero {topic}. Now I have {key_insight}.",
        "My {topic} journey from zero to hero.",
        "The moment I discovered {key_insight}, everything changed.",
    ],
    "statistic": [
        "Only 1% of people know this {topic} trick.",
        "{key_insight} — the numbers don't lie.",
        "This one {topic} tip increased results by 300%.",
        "Studies show that {key_insight}.",
    ],
    "controversy": [
        "{topic} is a lie. Here's the truth.",
        "Stop doing {topic} the wrong way.",
        "Everyone is wrong about {topic}.",
        "The biggest {topic} myth debunked.",
    ],
}


def generate_hooks_local(
    transcript_text: str,
    topics: list[str],
    styles: list[str] | None = None,
) -> list[dict]:
    """Generate hooks using template-based approach (no API needed)."""
    if not styles:
        styles = ["question", "bold_claim", "story_opener"]

    topic = topics[0] if topics else "this"
    # Extract a key insight from the first meaningful sentence
    sentences = [s.strip() for s in transcript_text.split(".") if len(s.strip()) > 20]
    key_insight = sentences[0] if sentences else "something incredible"

    hooks = []
    for style in styles:
        templates = HOOK_TEMPLATES.get(style, HOOK_TEMPLATES["question"])
        for template in templates[:2]:
            hook = template.format(topic=topic, key_insight=key_insight, audience="people")
            hooks.append({"style": style, "text": hook})

    return hooks


async def generate_hooks_openai(
    transcript_text: str,
    topics: list[str],
    niche: str | None = None,
    num_hooks: int = 5,
) -> list[dict]:
    """Generate hooks using OpenAI API."""
    if not settings.openai_api_key:
        return generate_hooks_local(transcript_text, topics)

    try:
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.openai_api_key)

        niche_context = f" for the {niche} niche" if niche else ""
        prompt = (
            f"Generate {num_hooks} viral video hooks"
            f"{niche_context} based on this transcript excerpt:\n\n"

            f'"{transcript_text[:500]}"\n\n'
            f"Topics: {', '.join(topics)}\n\n"
            "Generate hooks in these styles:\n"
            "1. Question hook (creates curiosity)\n"
            "2. Bold claim (makes a strong statement)\n"
            "3. Story opener (starts a narrative)\n"
            "4. Statistic hook (uses numbers)\n"
            "5. Controversy hook (challenges beliefs)\n\n"
            'Return as JSON array: [{"style": "question", "text": "hook text"}]'
        )

        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a viral content expert. "
                    "Generate hooks that stop the scroll.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.8,
            max_tokens=500,
        )

        raw_content = response.choices[0].message.content or "[]"
        # Extract JSON from response
        if "```json" in raw_content:
            raw_content = raw_content.split("```json")[1].split("```")[0]
        elif "```" in raw_content:
            raw_content = raw_content.split("```")[1].split("```")[0]

        return json.loads(raw_content.strip())

    except Exception as e:
        logger.warning(f"OpenAI hook generation failed: {e}")
        return generate_hooks_local(transcript_text, topics)


def generate_title(transcript_text: str, topics: list[str], platform: str = "tiktok") -> str:
    """Generate a platform-optimized title."""
    sentences = [s.strip() for s in transcript_text.split(".") if len(s.strip()) > 10]
    core_idea = sentences[0] if sentences else "Amazing content"

    if platform == "youtube_shorts":
        return f"{core_idea} #shorts"
    elif platform == "instagram_reels":
        return core_idea[:100]
    else:  # tiktok
        return core_idea[:150]


def generate_caption(
    transcript_text: str,
    topics: list[str],
    platform: str = "tiktok",
) -> str:
    """Generate an engaging caption with CTA."""
    topic = topics[0] if topics else "this"

    ctas = [
        f"Follow for more {topic} tips!",
        "Save this for later!",
        "Share with someone who needs to hear this!",
        "Comment your thoughts below!",
        "Double tap if you agree!",
    ]

    summary = transcript_text[:100].strip()
    if not summary.endswith("."):
        summary = summary.rsplit(" ", 1)[0] + "..."

    import random

    cta = random.choice(ctas)
    return f"{summary}\n\n{cta}"


def generate_hashtags(
    topics: list[str],
    niche: str | None = None,
    platform: str = "tiktok",
    count: int = 10,
) -> list[str]:
    """Generate a mix of trending, niche, and general hashtags."""
    hashtags = set()

    # Topic-based
    for topic in topics:
        hashtags.add(f"#{topic}")
        hashtags.add(f"#{topic}tips")

    # Niche-based
    if niche:
        hashtags.add(f"#{niche}")
        hashtags.add(f"#{niche}life")
        hashtags.add(f"#{niche}tips")

    # Platform-specific trending
    platform_tags = {
        "tiktok": ["#fyp", "#foryou", "#viral", "#trending", "#foryoupage"],
        "instagram_reels": ["#reels", "#reelsviral", "#explorepage", "#trending", "#instagood"],
        "youtube_shorts": ["#shorts", "#youtubeshorts", "#viral", "#trending", "#subscribe"],
    }
    for tag in platform_tags.get(platform, platform_tags["tiktok"]):
        hashtags.add(tag)

    # General viral tags
    general_tags = ["#motivation", "#success", "#growth", "#mindset", "#learn"]
    for tag in general_tags:
        if len(hashtags) < count:
            hashtags.add(tag)

    return list(hashtags)[:count]


def generate_all_content(
    transcript_text: str,
    topics: list[str],
    niche: str | None = None,
    hook_styles: list[str] | None = None,
) -> dict:
    """Generate all content (hooks, titles, caption, hashtags) for a clip."""
    hooks = generate_hooks_local(transcript_text, topics, hook_styles)

    return {
        "hooks": hooks,
        "title": generate_title(transcript_text, topics),
        "title_tiktok": generate_title(transcript_text, topics, "tiktok"),
        "title_reels": generate_title(transcript_text, topics, "instagram_reels"),
        "title_shorts": generate_title(transcript_text, topics, "youtube_shorts"),
        "caption": generate_caption(transcript_text, topics),
        "hashtags": generate_hashtags(topics, niche),
    }
