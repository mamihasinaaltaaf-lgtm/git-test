# Data Flow Diagram

## Video Processing Pipeline

```
User uploads video
        │
        ▼
┌───────────────────┐
│   Upload Handler   │──────► S3/Local Storage
│   (validate, store)│        (raw video)
└────────┬──────────┘
         │
         ▼  (Celery Task)
┌───────────────────┐
│  Audio Extraction  │──────► temp audio file
│  (FFmpeg)          │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Transcription     │──────► Transcript DB
│  (Whisper)         │        {text, timestamps,
└────────┬──────────┘         segments[]}
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌────────────┐
│  NLP   │ │  Scene     │
│Analyzer│ │ Detection  │
│        │ │  (FFmpeg)  │
└───┬────┘ └─────┬──────┘
    │             │
    ▼             ▼
┌─────────────────────────┐
│  Emotion Detection      │
│  (combine NLP + scene)  │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  Segment Analysis       │
│  ┌─────────────────┐    │
│  │ For each window: │    │
│  │ - emotional_spike│    │
│  │ - curiosity_gap  │    │
│  │ - retention_prob │    │
│  │ - trend_align    │    │
│  │ - pacing_score   │    │
│  └─────────────────┘    │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  Virality Scoring       │──────► Scored segments
│  (weighted formula)     │        stored in DB
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  Clip Selection         │
│  - Rank by score        │
│  - Deduplicate overlaps │
│  - Select top N clips   │
└───────────┬─────────────┘
            │
      ┌─────┴─────┐
      ▼           ▼
┌──────────┐ ┌──────────────┐
│  Content │ │  Clip        │
│ Generator│ │  Extraction  │
│ (hooks,  │ │  (FFmpeg)    │
│  titles) │ │              │
└────┬─────┘ └──────┬───────┘
     │               │
     ▼               ▼
┌─────────────────────────┐
│  Optimization Engine    │
│  - Platform formatting  │
│  - Subtitle burning     │
│  - Duration adjustment  │
│  - Pacing optimization  │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────┐
│  Output Storage         │──────► S3/Local
│  - TikTok version       │        (processed clips)
│  - Reels version        │
│  - Shorts version       │
└───────────┬─────────────┘
            │
            ▼
     User downloads /
     previews clips

```

## Feedback Loop Data Flow

```
User publishes clip
        │
        ▼
┌───────────────────┐
│  Performance Data  │◄──── Manual input or
│  (views, likes,    │      API integration
│   watch time,      │
│   shares)          │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Reward Calculator │
│  actual / predicted│
│  performance ratio │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Model Updater     │
│  - Update weights  │
│  - Per-niche learn │
│  - Store history   │
└────────┬──────────┘
         │
         ▼
  Improved future
  clip selection
```

## Trend Analysis Data Flow

```
┌───────────────────┐
│  Trend Database    │◄──── Scheduled updates
│  (patterns, hooks, │      (daily cron job)
│   topics, formats) │
└────────┬──────────┘
         │
         ▼
┌───────────────────┐
│  Trend Alignment   │
│  Calculator        │
│  - Topic match     │
│  - Format match    │
│  - Hook similarity │
└────────┬──────────┘
         │
         ▼
  Score fed into
  Virality Engine
```
