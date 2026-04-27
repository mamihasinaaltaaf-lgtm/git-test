import { useState } from 'react'
import { Settings as SettingsIcon, Save, Crown } from 'lucide-react'
import { api } from '../services/api'
import type { User } from '../types'

interface SettingsProps {
  user: User
}

const NICHES = [
  'business', 'fitness', 'motivation', 'technology',
  'education', 'finance', 'entertainment', 'lifestyle',
  'marketing', 'relationships',
]

const PLATFORMS = ['tiktok', 'instagram_reels', 'youtube_shorts']

const HOOK_STYLES = ['question', 'bold_claim', 'story_opener', 'statistic', 'controversy']

const TONES = ['conversational', 'authoritative', 'energetic', 'inspirational', 'informative', 'trustworthy']

export default function Settings({ user }: SettingsProps) {
  const [niche, setNiche] = useState('')
  const [audienceType, setAudienceType] = useState('')
  const [tone, setTone] = useState('')
  const [platforms, setPlatforms] = useState<string[]>(['tiktok', 'instagram_reels', 'youtube_shorts'])
  const [clipDuration, setClipDuration] = useState(30)
  const [hookStyle, setHookStyle] = useState('')
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)

  const handleSave = async () => {
    setSaving(true)
    setSaved(false)
    try {
      await api.put('/api/v1/auth/preferences', {
        niche: niche || null,
        audience_type: audienceType || null,
        tone: tone || null,
        preferred_platforms: platforms,
        preferred_clip_duration: clipDuration,
        hook_style: hookStyle || null,
      })
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    } catch {
      alert('Failed to save preferences')
    } finally {
      setSaving(false)
    }
  }

  const togglePlatform = (platform: string) => {
    setPlatforms(prev =>
      prev.includes(platform)
        ? prev.filter(p => p !== platform)
        : [...prev, platform]
    )
  }

  return (
    <div className="max-w-2xl mx-auto space-y-8">
      <div>
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <SettingsIcon className="h-7 w-7 text-brand-500" />
          Settings
        </h1>
        <p className="text-gray-400 mt-1">
          Personalize your AI to match your niche and audience
        </p>
      </div>

      {/* Current Plan */}
      <div className="card border-brand-600/30">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Crown className="h-6 w-6 text-yellow-400" />
            <div>
              <p className="font-medium capitalize">{user.tier} Plan</p>
              <p className="text-sm text-gray-400">{user.email}</p>
            </div>
          </div>
          {user.tier === 'free' && (
            <button className="btn-primary text-sm">Upgrade</button>
          )}
        </div>
      </div>

      {/* Personalization */}
      <div className="card space-y-6">
        <h2 className="text-lg font-semibold">Content Personalization</h2>

        {/* Niche */}
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-2">Niche</label>
          <div className="flex flex-wrap gap-2">
            {NICHES.map(n => (
              <button
                key={n}
                onClick={() => setNiche(niche === n ? '' : n)}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  niche === n
                    ? 'bg-brand-600 text-white'
                    : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                }`}
              >
                {n}
              </button>
            ))}
          </div>
        </div>

        {/* Audience */}
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1">Target Audience</label>
          <input
            type="text"
            value={audienceType}
            onChange={e => setAudienceType(e.target.value)}
            className="input-field"
            placeholder="e.g., Gen Z entrepreneurs, fitness beginners, tech professionals"
          />
        </div>

        {/* Tone */}
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-2">Content Tone</label>
          <div className="flex flex-wrap gap-2">
            {TONES.map(t => (
              <button
                key={t}
                onClick={() => setTone(tone === t ? '' : t)}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  tone === t
                    ? 'bg-brand-600 text-white'
                    : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                }`}
              >
                {t}
              </button>
            ))}
          </div>
        </div>

        {/* Platforms */}
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-2">Target Platforms</label>
          <div className="flex flex-wrap gap-2">
            {PLATFORMS.map(p => (
              <button
                key={p}
                onClick={() => togglePlatform(p)}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  platforms.includes(p)
                    ? 'bg-brand-600 text-white'
                    : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                }`}
              >
                {p.replace('_', ' ')}
              </button>
            ))}
          </div>
        </div>

        {/* Hook Style */}
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-2">Preferred Hook Style</label>
          <div className="flex flex-wrap gap-2">
            {HOOK_STYLES.map(h => (
              <button
                key={h}
                onClick={() => setHookStyle(hookStyle === h ? '' : h)}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                  hookStyle === h
                    ? 'bg-brand-600 text-white'
                    : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
                }`}
              >
                {h.replace('_', ' ')}
              </button>
            ))}
          </div>
        </div>

        {/* Clip Duration */}
        <div>
          <label className="block text-sm font-medium text-gray-400 mb-1">
            Preferred Clip Duration: {clipDuration}s
          </label>
          <input
            type="range"
            min={15}
            max={90}
            step={5}
            value={clipDuration}
            onChange={e => setClipDuration(Number(e.target.value))}
            className="w-full accent-brand-500"
          />
          <div className="flex justify-between text-xs text-gray-500 mt-1">
            <span>15s</span>
            <span>45s</span>
            <span>90s</span>
          </div>
        </div>

        {/* Save */}
        <button
          onClick={handleSave}
          className="btn-primary flex items-center gap-2"
          disabled={saving}
        >
          <Save className="h-4 w-4" />
          {saving ? 'Saving...' : saved ? 'Saved!' : 'Save Preferences'}
        </button>
      </div>
    </div>
  )
}
