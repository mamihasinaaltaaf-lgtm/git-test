import { Clock, Hash, MessageSquare, Download } from 'lucide-react'
import ViralityGauge from './ViralityGauge'
import type { Clip } from '../types'

interface ClipCardProps {
  clip: Clip
  onDownload?: (clipId: number, platform: string) => void
}

export default function ClipCard({ clip, onDownload }: ClipCardProps) {
  const formatTime = (seconds: number) => {
    const m = Math.floor(seconds / 60)
    const s = Math.floor(seconds % 60)
    return `${m}:${s.toString().padStart(2, '0')}`
  }

  return (
    <div className="card hover:border-gray-700 transition-colors">
      <div className="flex items-start justify-between mb-4">
        <div>
          <span className="text-xs font-medium text-brand-400 uppercase tracking-wider">
            Clip #{clip.rank}
          </span>
          <div className="flex items-center gap-2 mt-1 text-sm text-gray-400">
            <Clock className="h-3.5 w-3.5" />
            <span>{formatTime(clip.start_time)} - {formatTime(clip.end_time)}</span>
            <span className="text-gray-600">|</span>
            <span>{Math.round(clip.duration)}s</span>
          </div>
        </div>
        <ViralityGauge score={clip.virality_score} size="sm" />
      </div>

      {clip.transcript_text && (
        <p className="text-sm text-gray-300 mb-4 line-clamp-3">
          "{clip.transcript_text}"
        </p>
      )}

      {clip.content && (
        <div className="space-y-3 mb-4">
          {clip.content.hooks.length > 0 && (
            <div>
              <p className="text-xs font-medium text-gray-500 mb-1 flex items-center gap-1">
                <MessageSquare className="h-3 w-3" /> Hooks
              </p>
              <div className="space-y-1">
                {clip.content.hooks.slice(0, 3).map((hook, i) => (
                  <p key={i} className="text-xs text-gray-400 bg-gray-800 rounded px-2 py-1">
                    <span className="text-brand-400 font-medium">{hook.style}:</span> {hook.text}
                  </p>
                ))}
              </div>
            </div>
          )}

          {clip.content.hashtags.length > 0 && (
            <div className="flex items-start gap-1">
              <Hash className="h-3 w-3 text-gray-500 mt-0.5 flex-shrink-0" />
              <p className="text-xs text-blue-400 flex flex-wrap gap-1">
                {clip.content.hashtags.slice(0, 6).map((tag, i) => (
                  <span key={i}>{tag}</span>
                ))}
              </p>
            </div>
          )}
        </div>
      )}

      {onDownload && (
        <div className="flex gap-2">
          {clip.has_tiktok && (
            <button
              onClick={() => onDownload(clip.id, 'tiktok')}
              className="btn-secondary text-xs flex items-center gap-1"
            >
              <Download className="h-3 w-3" /> TikTok
            </button>
          )}
          {clip.has_reels && (
            <button
              onClick={() => onDownload(clip.id, 'instagram_reels')}
              className="btn-secondary text-xs flex items-center gap-1"
            >
              <Download className="h-3 w-3" /> Reels
            </button>
          )}
          {clip.has_shorts && (
            <button
              onClick={() => onDownload(clip.id, 'youtube_shorts')}
              className="btn-secondary text-xs flex items-center gap-1"
            >
              <Download className="h-3 w-3" /> Shorts
            </button>
          )}
        </div>
      )}
    </div>
  )
}
