# ViralAI Agent

> Turn long-form videos into high-performing viral short-form content using AI.

ViralAI Agent is a scalable SaaS platform that leverages multi-layer AI to analyze, clip, score, and optimize video content for maximum virality across TikTok, Instagram Reels, and YouTube Shorts.

## 🏗️ Architecture

The platform consists of 4 AI layers working in concert:

1. **Content Understanding** — Speech-to-text (Whisper), NLP analysis, emotion detection, scene detection
2. **Viral Intelligence Engine** — Virality scoring based on emotional spikes, curiosity gaps, retention probability, and trend alignment
3. **Content Generation** — AI-generated hooks, titles, captions, and hashtags
4. **Optimization Engine** — Platform-specific adaptation (duration, format, subtitles, pacing)

Plus cross-cutting systems:
- **Feedback Loop** — Tracks performance metrics and improves future clip selection via reinforcement learning
- **Trend Analysis** — Identifies viral patterns, hooks, and high-performing formats
- **Personalization Engine** — Adapts content to user niche and audience psychology

## ⚙️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python + FastAPI |
| AI/ML | OpenAI API, Whisper, spaCy, TextBlob |
| Video Processing | FFmpeg, MoviePy |
| Database | PostgreSQL + SQLAlchemy |
| Cache | Redis |
| Task Queue | Celery + Redis |
| Frontend | React + TypeScript + Vite |
| Storage | AWS S3 (or local filesystem) |
| Auth | JWT (jose) |

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis
- FFmpeg

### Backend Setup

```bash
cd backend
pip install -e ".[dev]"

# Set environment variables
cp .env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

### Docker (Recommended)

```bash
docker-compose up --build
```

The app will be available at:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register a new user |
| POST | `/api/v1/auth/login` | Login and get JWT token |
| POST | `/api/v1/videos/upload` | Upload a video for processing |
| GET | `/api/v1/videos/{id}` | Get video details and status |
| GET | `/api/v1/videos/{id}/clips` | Get generated clips |
| GET | `/api/v1/clips/{id}` | Get clip details with viral score |
| POST | `/api/v1/clips/{id}/download` | Download optimized clip |
| GET | `/api/v1/analytics/dashboard` | Get analytics dashboard data |
| GET | `/api/v1/trends/current` | Get current trending patterns |
| PUT | `/api/v1/users/preferences` | Update user niche/audience preferences |

## 💰 Pricing Tiers

| Feature | Free | Creator ($19/mo) | Pro ($49/mo) | Agency ($149/mo) |
|---------|------|-------------------|--------------|------------------|
| Videos/month | 3 | 25 | 100 | Unlimited |
| Clips per video | 3 | 10 | 25 | Unlimited |
| Platforms | 1 | 3 | 3 | 3 |
| Viral scoring | Basic | Advanced | Advanced | Advanced |
| Hook generation | 1 style | 3 styles | 5 styles | 10 styles |
| Analytics | Basic | Standard | Advanced | Advanced + API |
| API access | ❌ | ❌ | ✓ | ✓ |
| Priority processing | ❌ | ❌ | ✓ | ✓ |
| Custom branding | ❌ | ❌ | ❌ | ✓ |

## 📁 Project Structure

```
viralai-agent/
├── docs/                          # Architecture & strategy docs
│   ├── ARCHITECTURE.md
│   ├── DATA_FLOW.md
│   ├── SCALING.md
│   └── GO_TO_MARKET.md
├── backend/
│   ├── app/
│   │   ├── main.py                # FastAPI application entry
│   │   ├── config.py              # Settings & env config
│   │   ├── models/                # SQLAlchemy ORM models
│   │   ├── schemas/               # Pydantic request/response schemas
│   │   ├── api/v1/                # API route handlers
│   │   ├── services/              # Business logic & AI layers
│   │   ├── core/                  # Security, DB, utilities
│   │   └── tasks/                 # Celery async tasks
│   ├── alembic/                   # Database migrations
│   ├── pyproject.toml
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/            # Reusable UI components
│   │   ├── pages/                 # Page-level components
│   │   ├── services/              # API client
│   │   ├── hooks/                 # Custom React hooks
│   │   └── types/                 # TypeScript type definitions
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## 📄 License

MIT
