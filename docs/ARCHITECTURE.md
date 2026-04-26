# System Architecture

## Overview

ViralAI Agent is a multi-layered AI system designed to transform long-form video content into optimized, viral short-form clips. The architecture follows a microservices-ready monolith pattern — starting as a well-structured monolith that can be decomposed into microservices as scale demands.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FRONTEND (React)                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │
│  │  Upload   │ │Dashboard │ │ Clip     │ │    Analytics     │  │
│  │  Page     │ │  Page    │ │ Editor   │ │    Dashboard     │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘  │
└───────────────────────────┬─────────────────────────────────────┘
                            │ REST API (HTTPS)
┌───────────────────────────┴─────────────────────────────────────┐
│                     API GATEWAY (FastAPI)                        │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │
│  │  Auth     │ │ Video    │ │  Clip    │ │   Analytics      │  │
│  │  Router   │ │ Router   │ │  Router  │ │   Router         │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘  │
└───────────────────────────┬─────────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────────┐
│                      SERVICE LAYER                               │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              LAYER 1: Content Understanding              │    │
│  │  ┌────────────┐ ┌──────────┐ ┌─────────┐ ┌──────────┐  │    │
│  │  │  Whisper    │ │   NLP    │ │Emotion  │ │  Scene   │  │    │
│  │  │  STT       │ │ Analyzer │ │Detector │ │ Detector │  │    │
│  │  └────────────┘ └──────────┘ └─────────┘ └──────────┘  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                            │                                     │
│  ┌─────────────────────────┴───────────────────────────────┐    │
│  │           LAYER 2: Viral Intelligence Engine             │    │
│  │  ┌────────────┐ ┌──────────┐ ┌─────────────────────┐   │    │
│  │  │  Virality   │ │ Segment  │ │  Trend Alignment    │   │    │
│  │  │  Scorer     │ │ Ranker   │ │  Calculator         │   │    │
│  │  └────────────┘ └──────────┘ └─────────────────────┘   │    │
│  └─────────────────────────────────────────────────────────┘    │
│                            │                                     │
│  ┌─────────────────────────┴───────────────────────────────┐    │
│  │            LAYER 3: Content Generation                   │    │
│  │  ┌────────────┐ ┌──────────┐ ┌─────────┐ ┌──────────┐  │    │
│  │  │   Hook     │ │  Title   │ │Caption  │ │ Hashtag  │  │    │
│  │  │ Generator  │ │Generator │ │Generator│ │Generator │  │    │
│  │  └────────────┘ └──────────┘ └─────────┘ └──────────┘  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                            │                                     │
│  ┌─────────────────────────┴───────────────────────────────┐    │
│  │            LAYER 4: Optimization Engine                  │    │
│  │  ┌────────────┐ ┌──────────┐ ┌─────────────────────┐   │    │
│  │  │  Platform   │ │ Format   │ │  Subtitle/Pacing    │   │    │
│  │  │  Adapter    │ │ Optimizer│ │  Optimizer           │   │    │
│  │  └────────────┘ └──────────┘ └─────────────────────┘   │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │               CROSS-CUTTING SERVICES                      │   │
│  │  ┌────────────┐ ┌──────────────┐ ┌───────────────────┐  │   │
│  │  │  Feedback   │ │    Trend     │ │  Personalization  │  │   │
│  │  │  Loop       │ │   Analyzer   │ │  Engine           │  │   │
│  │  └────────────┘ └──────────────┘ └───────────────────┘  │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────────┐
│                      DATA LAYER                                  │
│  ┌────────────┐ ┌──────────┐ ┌─────────┐ ┌──────────────────┐  │
│  │ PostgreSQL │ │  Redis   │ │  S3/    │ │   Celery +       │  │
│  │ (primary)  │ │ (cache)  │ │  Minio  │ │   Redis (queue)  │  │
│  └────────────┘ └──────────┘ └─────────┘ └──────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### API Gateway (FastAPI)
- JWT-based authentication
- Rate limiting per subscription tier
- Request validation via Pydantic
- OpenAPI documentation auto-generated
- CORS configured for frontend origin

### Layer 1: Content Understanding

**Transcription Service (Whisper)**
- Accepts audio extracted from uploaded video
- Returns timestamped transcript segments
- Supports multiple languages
- Fallback: OpenAI Whisper API → local whisper model

**NLP Analyzer**
- Topic extraction via TF-IDF + keyword density
- Sentiment analysis per segment (TextBlob/VADER)
- Named entity recognition (spaCy)
- Key phrase extraction

**Emotion Detector**
- Analyzes transcript segments for emotional peaks
- Scores: excitement, shock, humor, anger, inspiration
- Uses keyword + sentiment combined scoring
- Feeds into virality scoring

**Scene Detector**
- Detects visual scene changes via FFmpeg scene filter
- Identifies high-motion segments
- Maps scene boundaries to transcript timestamps

### Layer 2: Viral Intelligence Engine

**Virality Scoring Model**
```
V(segment) = w1 * EmotionalSpike(s)
           + w2 * CuriosityGap(s)
           + w3 * RetentionProbability(s)
           + w4 * TrendAlignment(s)
           + w5 * PacingScore(s)
```

Weights are initialized empirically and updated via the feedback loop.

**Segment Ranking**
- Scores all possible clip windows (15s, 30s, 60s)
- Applies overlap deduplication
- Returns top-N clips ranked by virality score

### Layer 3: Content Generation

Uses OpenAI GPT API to generate:
- **Hooks**: Multiple styles (question, bold claim, story opener, statistic, controversy)
- **Titles**: Platform-optimized (SEO for YouTube, catchy for TikTok)
- **Captions**: Engaging post text with CTAs
- **Hashtags**: Mix of trending, niche, and branded tags

### Layer 4: Optimization Engine

- **Format**: Converts to 9:16 (portrait) via smart crop (face detection center)
- **Duration**: Optimized per platform (TikTok: 15-60s, Reels: 15-90s, Shorts: 15-60s)
- **Subtitles**: Burned-in animated captions (word-by-word highlight)
- **Pacing**: Speed ramping for slow sections, b-roll suggestions

### Cross-Cutting Services

**Feedback Loop**
- Stores performance metrics (views, watch time, engagement rate)
- Computes reward signal: `reward = actual_performance / predicted_performance`
- Updates virality model weights using exponential moving average
- Tracks per-niche performance patterns

**Trend Analyzer**
- Maintains a trend database of viral patterns
- Identifies current trending: hooks, topics, formats, sounds
- Computes trend alignment score for each clip
- Updates daily via scheduled task

**Personalization Engine**
- User defines: niche, audience demographics, tone preference
- Adjusts virality weights per niche
- Customizes hook/caption style to audience psychology
- Learns from user's own clip performance history

## Security

- Passwords hashed with bcrypt
- JWT tokens with short expiry + refresh tokens
- File uploads validated (type, size limits per tier)
- SQL injection prevented via SQLAlchemy ORM
- CORS restricted to allowed origins
- Rate limiting per API key

## Scalability Path

See [SCALING.md](./SCALING.md) for the full scaling strategy.
