export interface User {
  id: number
  email: string
  username: string
  tier: string
  is_active: boolean
  created_at: string
}

export interface Video {
  id: number
  title: string
  original_filename: string
  duration: number
  status: string
  error_message: string | null
  clip_count: number
  created_at: string
}

export interface ClipContent {
  hooks: Array<{ style: string; text: string }>
  title: string | null
  caption: string | null
  hashtags: string[]
  title_tiktok: string | null
  title_reels: string | null
  title_shorts: string | null
}

export interface Clip {
  id: number
  video_id: number
  start_time: number
  end_time: number
  duration: number
  virality_score: number
  rank: number
  transcript_text: string | null
  has_tiktok: boolean
  has_reels: boolean
  has_shorts: boolean
  content: ClipContent | null
  created_at: string
}

export interface AnalyticsDashboard {
  total_videos: number
  total_clips: number
  avg_virality_score: number
  top_performing_clips: Array<{
    clip_id: number
    video_id: number
    virality_score: number
    duration: number
    rank: number
  }>
  virality_distribution: Array<{ range: string; count: number }>
  performance_over_time: Array<{ date: string; videos: number }>
  improvement_suggestions: string[]
}

export interface Trend {
  id: number
  category: string
  pattern: string
  description: string | null
  niche: string | null
  platform: string | null
  score: number
}
