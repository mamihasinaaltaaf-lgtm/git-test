import { Link } from 'react-router-dom'
import { Video, Scissors, TrendingUp, Lightbulb, Upload, ArrowRight } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { useApi } from '../hooks/useApi'
import ViralityGauge from '../components/ViralityGauge'
import type { AnalyticsDashboard, Video as VideoType } from '../types'

export default function Dashboard() {
  const { data: analytics, loading: analyticsLoading } = useApi<AnalyticsDashboard>('/api/v1/analytics/dashboard')
  const { data: videos, loading: videosLoading } = useApi<VideoType[]>('/api/v1/videos/?limit=5')

  if (analyticsLoading || videosLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand-500" />
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-gray-400 mt-1">Your viral content performance at a glance</p>
        </div>
        <Link to="/upload" className="btn-primary flex items-center gap-2">
          <Upload className="h-4 w-4" /> Upload Video
        </Link>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="card flex items-center gap-4">
          <div className="p-3 bg-blue-500/10 rounded-lg">
            <Video className="h-6 w-6 text-blue-400" />
          </div>
          <div>
            <p className="text-2xl font-bold">{analytics?.total_videos ?? 0}</p>
            <p className="text-sm text-gray-400">Videos</p>
          </div>
        </div>

        <div className="card flex items-center gap-4">
          <div className="p-3 bg-purple-500/10 rounded-lg">
            <Scissors className="h-6 w-6 text-purple-400" />
          </div>
          <div>
            <p className="text-2xl font-bold">{analytics?.total_clips ?? 0}</p>
            <p className="text-sm text-gray-400">Clips Generated</p>
          </div>
        </div>

        <div className="card flex items-center gap-4">
          <div className="p-3 bg-green-500/10 rounded-lg">
            <TrendingUp className="h-6 w-6 text-green-400" />
          </div>
          <div>
            <p className="text-2xl font-bold">
              {Math.round((analytics?.avg_virality_score ?? 0) * 100)}%
            </p>
            <p className="text-sm text-gray-400">Avg Viral Score</p>
          </div>
        </div>

        <div className="card flex items-center justify-center">
          <ViralityGauge score={analytics?.avg_virality_score ?? 0} size="lg" />
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Virality Distribution */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Virality Distribution</h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={analytics?.virality_distribution ?? []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="range" stroke="#9CA3AF" fontSize={12} />
                <YAxis stroke="#9CA3AF" fontSize={12} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151', borderRadius: '8px' }}
                  labelStyle={{ color: '#9CA3AF' }}
                />
                <Bar dataKey="count" fill="#5C7CFA" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Top Clips */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Top Performing Clips</h3>
          <div className="space-y-3">
            {(analytics?.top_performing_clips ?? []).map((clip, i) => (
              <Link
                key={clip.clip_id}
                to={`/video/${clip.video_id}`}
                className="flex items-center justify-between p-3 bg-gray-800 rounded-lg hover:bg-gray-750 transition-colors"
              >
                <div className="flex items-center gap-3">
                  <span className="text-lg font-bold text-gray-500 w-6">#{i + 1}</span>
                  <div>
                    <p className="text-sm font-medium">Clip #{clip.clip_id}</p>
                    <p className="text-xs text-gray-400">{Math.round(clip.duration)}s duration</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`text-sm font-bold ${
                    clip.virality_score >= 0.7 ? 'text-green-400' :
                    clip.virality_score >= 0.4 ? 'text-yellow-400' : 'text-red-400'
                  }`}>
                    {Math.round(clip.virality_score * 100)}%
                  </span>
                  <ArrowRight className="h-4 w-4 text-gray-500" />
                </div>
              </Link>
            ))}
            {(analytics?.top_performing_clips?.length ?? 0) === 0 && (
              <p className="text-sm text-gray-500 text-center py-4">
                No clips yet. Upload a video to get started!
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Suggestions */}
      {analytics?.improvement_suggestions && analytics.improvement_suggestions.length > 0 && (
        <div className="card border-brand-600/30">
          <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
            <Lightbulb className="h-5 w-5 text-yellow-400" /> Suggestions
          </h3>
          <ul className="space-y-2">
            {analytics.improvement_suggestions.map((suggestion, i) => (
              <li key={i} className="text-sm text-gray-300 flex items-start gap-2">
                <span className="text-brand-400 mt-0.5">•</span>
                {suggestion}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Recent Videos */}
      <div>
        <h3 className="text-lg font-semibold mb-4">Recent Videos</h3>
        <div className="space-y-3">
          {(videos ?? []).map(video => (
            <Link
              key={video.id}
              to={`/video/${video.id}`}
              className="card flex items-center justify-between hover:border-gray-700 transition-colors"
            >
              <div className="flex items-center gap-4">
                <div className="p-2 bg-gray-800 rounded-lg">
                  <Video className="h-5 w-5 text-gray-400" />
                </div>
                <div>
                  <p className="font-medium">{video.title}</p>
                  <p className="text-sm text-gray-400">
                    {Math.round(video.duration)}s • {video.clip_count} clips •{' '}
                    <span className={
                      video.status === 'completed' ? 'text-green-400' :
                      video.status === 'failed' ? 'text-red-400' : 'text-yellow-400'
                    }>
                      {video.status}
                    </span>
                  </p>
                </div>
              </div>
              <ArrowRight className="h-5 w-5 text-gray-500" />
            </Link>
          ))}
          {(videos?.length ?? 0) === 0 && (
            <div className="card text-center py-8">
              <Upload className="h-12 w-12 text-gray-600 mx-auto mb-3" />
              <p className="text-gray-400 mb-2">No videos yet</p>
              <Link to="/upload" className="btn-primary inline-flex items-center gap-2">
                <Upload className="h-4 w-4" /> Upload Your First Video
              </Link>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
