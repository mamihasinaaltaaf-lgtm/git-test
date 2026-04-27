import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { Upload as UploadIcon, Film, Loader } from 'lucide-react'
import { api } from '../services/api'

export default function Upload() {
  const navigate = useNavigate()
  const [file, setFile] = useState<File | null>(null)
  const [title, setTitle] = useState('')
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState('')
  const [error, setError] = useState('')
  const [dragOver, setDragOver] = useState(false)

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    const droppedFile = e.dataTransfer.files[0]
    if (droppedFile?.type.startsWith('video/')) {
      setFile(droppedFile)
      if (!title) setTitle(droppedFile.name.replace(/\.[^.]+$/, ''))
    }
  }, [title])

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0]
    if (selectedFile) {
      setFile(selectedFile)
      if (!title) setTitle(selectedFile.name.replace(/\.[^.]+$/, ''))
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setUploading(true)
    setError('')
    setProgress('Uploading video...')

    const formData = new FormData()
    formData.append('file', file)
    formData.append('title', title || file.name)

    try {
      setProgress('Processing video with AI...')
      const res = await api.post('/api/v1/videos/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 300000, // 5 min timeout for processing
      })

      navigate(`/video/${res.data.id}`)
    } catch (err: unknown) {
      if (err && typeof err === 'object' && 'response' in err) {
        const axiosErr = err as { response?: { data?: { detail?: string } } }
        setError(axiosErr.response?.data?.detail || 'Upload failed')
      } else {
        setError('Upload failed')
      }
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Upload Video</h1>
        <p className="text-gray-400 mt-1">
          Upload a long-form video and our AI will extract viral clips
        </p>
      </div>

      {error && (
        <div className="bg-red-500/10 border border-red-500/20 text-red-400 rounded-lg p-4 text-sm">
          {error}
        </div>
      )}

      {/* Drop Zone */}
      <div
        className={`card border-2 border-dashed ${
          dragOver ? 'border-brand-500 bg-brand-500/5' : 'border-gray-700'
        } transition-colors cursor-pointer`}
        onDragOver={e => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => document.getElementById('file-input')?.click()}
      >
        <div className="py-12 text-center">
          {file ? (
            <div className="space-y-2">
              <Film className="h-12 w-12 text-brand-400 mx-auto" />
              <p className="font-medium">{file.name}</p>
              <p className="text-sm text-gray-400">
                {(file.size / 1024 / 1024).toFixed(1)} MB
              </p>
            </div>
          ) : (
            <div className="space-y-2">
              <UploadIcon className="h-12 w-12 text-gray-500 mx-auto" />
              <p className="font-medium">Drop your video here</p>
              <p className="text-sm text-gray-400">
                or click to browse • MP4, MOV, AVI, WebM up to 500MB
              </p>
            </div>
          )}
        </div>
        <input
          id="file-input"
          type="file"
          accept="video/*"
          className="hidden"
          onChange={handleFileSelect}
        />
      </div>

      {/* Title Input */}
      <div>
        <label className="block text-sm font-medium text-gray-400 mb-1">
          Video Title
        </label>
        <input
          type="text"
          value={title}
          onChange={e => setTitle(e.target.value)}
          className="input-field"
          placeholder="My awesome video"
        />
      </div>

      {/* Upload Button */}
      <button
        onClick={handleUpload}
        className="btn-primary w-full flex items-center justify-center gap-2"
        disabled={!file || uploading}
      >
        {uploading ? (
          <>
            <Loader className="h-4 w-4 animate-spin" />
            {progress}
          </>
        ) : (
          <>
            <UploadIcon className="h-4 w-4" />
            Upload & Process
          </>
        )}
      </button>

      {/* Info */}
      <div className="card bg-gray-900/50">
        <h3 className="font-medium mb-2">What happens next?</h3>
        <ol className="text-sm text-gray-400 space-y-1.5 list-decimal list-inside">
          <li>AI transcribes your video using Whisper</li>
          <li>NLP engine analyzes topics, emotions, and keywords</li>
          <li>Virality scoring ranks the best clip segments</li>
          <li>AI generates hooks, titles, captions, and hashtags</li>
          <li>Clips are optimized for TikTok, Reels, and Shorts</li>
        </ol>
      </div>
    </div>
  )
}
