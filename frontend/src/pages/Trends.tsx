import { TrendingUp, Flame, Layout, MessageSquare } from 'lucide-react'
import { useApi } from '../hooks/useApi'
import type { Trend } from '../types'

const categoryIcons: Record<string, React.ReactNode> = {
  hook: <MessageSquare className="h-5 w-5 text-purple-400" />,
  topic: <Flame className="h-5 w-5 text-orange-400" />,
  format: <Layout className="h-5 w-5 text-blue-400" />,
}

const categoryColors: Record<string, string> = {
  hook: 'border-purple-500/20 bg-purple-500/5',
  topic: 'border-orange-500/20 bg-orange-500/5',
  format: 'border-blue-500/20 bg-blue-500/5',
}

export default function Trends() {
  const { data: trends, loading } = useApi<Trend[]>('/api/v1/trends/current')

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-brand-500" />
      </div>
    )
  }

  const hookTrends = trends?.filter(t => t.category === 'hook') ?? []
  const topicTrends = trends?.filter(t => t.category === 'topic') ?? []
  const formatTrends = trends?.filter(t => t.category === 'format') ?? []

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <TrendingUp className="h-7 w-7 text-brand-500" />
          Trending Now
        </h1>
        <p className="text-gray-400 mt-1">
          Current viral patterns to align your content with
        </p>
      </div>

      {/* Hook Trends */}
      <TrendSection title="Viral Hooks" icon="hook" trends={hookTrends} />

      {/* Topic Trends */}
      <TrendSection title="Trending Topics" icon="topic" trends={topicTrends} />

      {/* Format Trends */}
      <TrendSection title="Popular Formats" icon="format" trends={formatTrends} />
    </div>
  )
}

function TrendSection({ title, icon, trends }: { title: string; icon: string; trends: Trend[] }) {
  return (
    <div>
      <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
        {categoryIcons[icon]} {title}
      </h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {trends.map(trend => (
          <div
            key={trend.id}
            className={`card border ${categoryColors[trend.category] ?? ''}`}
          >
            <div className="flex items-start justify-between mb-2">
              <h3 className="font-medium capitalize">
                {trend.pattern.replace(/_/g, ' ')}
              </h3>
              <span className="text-xs font-bold text-brand-400">
                {Math.round(trend.score * 100)}%
              </span>
            </div>
            {trend.description && (
              <p className="text-sm text-gray-400">{trend.description}</p>
            )}
            {trend.platform && (
              <span className="inline-block mt-2 text-xs bg-gray-800 rounded px-2 py-0.5 text-gray-400">
                {trend.platform}
              </span>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
