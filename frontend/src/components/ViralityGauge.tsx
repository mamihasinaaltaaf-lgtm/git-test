interface ViralityGaugeProps {
  score: number
  size?: 'sm' | 'md' | 'lg'
}

export default function ViralityGauge({ score, size = 'md' }: ViralityGaugeProps) {
  const percentage = Math.round(score * 100)

  const getColor = () => {
    if (percentage >= 70) return 'text-green-400'
    if (percentage >= 40) return 'text-yellow-400'
    return 'text-red-400'
  }

  const getBgColor = () => {
    if (percentage >= 70) return 'bg-green-400'
    if (percentage >= 40) return 'bg-yellow-400'
    return 'bg-red-400'
  }

  const sizeClasses = {
    sm: 'h-12 w-12 text-sm',
    md: 'h-16 w-16 text-lg',
    lg: 'h-24 w-24 text-2xl',
  }

  return (
    <div className="flex flex-col items-center gap-1">
      <div
        className={`${sizeClasses[size]} rounded-full border-2 border-gray-700 flex items-center justify-center font-bold ${getColor()} relative overflow-hidden`}
      >
        <div
          className={`absolute bottom-0 left-0 right-0 ${getBgColor()} opacity-20 transition-all duration-500`}
          style={{ height: `${percentage}%` }}
        />
        <span className="relative z-10">{percentage}</span>
      </div>
      <span className="text-xs text-gray-500">Viral Score</span>
    </div>
  )
}
