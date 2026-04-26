import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Clock, Film, AlertCircle } from 'lucide-react'
import { useApi } from '../hooks/useApi'
import ClipCard from '../components/ClipCard'
import { api } from '../services/api'
import type { Video, Clip } from '../types'

export default function VideoDetail() {
  const { id } = useParams<{ id: string }>()
  const { data: video, loading: videoLoading } = useApi<Video>(`/api/v1/videos/${id}`)
  const { data: clips, loading: clipsLoading } = useApi<Clip[]>(`/api/v1/clips/video/${id}`)

  const handleDownload = async (clipId: number, platform: string) => {
    try {
      const res = await api.post(
        `/api/v1/clips/${clipId}/download`,
        { platform },
        { responseType: 'blob' }
      )
      const url = window.URL.createObjectURL(new Blob([res.data]))
      const link = document.createElement('a')
      link.href = url
      link.download = `viralai_clip_${clipId}_${platform}.mp4`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch {
      alert('Download not available — clip files are generated during video processing')
    }
  }

  if (videoLoading || clipsLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand-500" />
      </div>
    )
  }

  if (!video) {
    return (
      <div className="text-center py-12">
        <AlertCircle className="h-12 w-12 text-red-400 mx-auto mb-3" />
        <p className="text-gray-400">Video not found</p>
        <Link to="/" className="btn-primary mt-4 inline-block">Back to Dashboard</Link>
      </div>
    )
  }

  const statusColors: Record<string, string> = {
    completed: 'bg-green-500/10 text-green-400 border-green-500/20',
    failed: 'bg-red-500/10 text-red-400 border-red-500/20',
    processing: 'bg-yellow-500/10 text-yellow-400 border-yellow-500/20',
    uploaded: 'bg-blue-500/10 text-blue-400 border-blue-500/20',
  }

  return (
    <div className="space-y-6">
      <Link to="/" className="inline-flex items-center gap-2 text-gray-400 hover:text-gray-200 transition-colors">
        <ArrowLeft className="h-4 w-4" /> Back to Dashboard
      </Link>

      {/* Video Info */}
      <div className="card">
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-gray-800 rounded-lg">
              <Film className="h-8 w-8 text-brand-400" />
            </div>
            <div>
              <h1 className="text-xl font-bold">{video.title}</h1>
              <div className="flex items-center gap-3 mt-1 text-sm text-gray-400">
                <span className="flex items-center gap-1">
                  <Clock className="h-3.5 w-3.5" />
                  {Math.round(video.duration)}s
                </span>
                <span>•</span>
                <span>{video.clip_count} clips</span>
                <span>•</span>
                <span>{video.original_filename}</span>
              </div>
            </div>
          </div>
          <span className={`text-xs font-medium px-3 py-1 rounded-full border ${
            statusColors[video.status] ?? statusColors.processing
          }`}>
            {video.status}
          </span>
        </div>

        {video.error_message && (
          <div className="mt-4 bg-red-500/10 border border-red-500/20 text-red-400 rounded-lg p-3 text-sm">
            {video.error_message}
          </div>
        )}
      </div>

      {/* Clips */}
      <div>
        <h2 className="text-lg font-semibold mb-4">
          Generated Clips ({clips?.length ?? 0})
        </h2>

        {clips && clips.length > 0 ? (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {clips.map(clip => (
              <ClipCard key={clip.id} clip={clip} onDownload={handleDownload} />
            ))}
          </div>
        ) : (
          <div className="card text-center py-8">
            <p className="text-gray-400">
              {video.status === 'completed'
                ? 'No clips were generated for this video'
                : 'Clips will appear here once processing is complete'}
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
