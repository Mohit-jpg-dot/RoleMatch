import React from 'react'

export default function RadarChart({ data = [] }) {
  if (!data.length) return null

  const size = 300
  const center = size / 2
  const radius = 98
  const levels = [25, 50, 75, 100]
  const count = data.length

  const angleFor = (idx) => (Math.PI * 2 * idx) / count - Math.PI / 2

  const pointAt = (idx, value) => {
    const r = (value / 100) * radius
    const angle = angleFor(idx)
    return [center + r * Math.cos(angle), center + r * Math.sin(angle)]
  }

  const polygonPoints = data
    .map((d, i) => pointAt(i, d.Proficiency).join(','))
    .join(' ')

  return (
    <div className="flex flex-col items-center">
      <svg viewBox={`0 0 ${size} ${size}`} className="w-full max-w-[310px] overflow-visible">
        {/* Concentric grid polygons */}
        {levels.map((lvl) => {
          const pts = data
            .map((_, i) => pointAt(i, lvl).join(','))
            .join(' ')
          return (
            <polygon
              key={lvl}
              points={pts}
              fill="none"
              className="stroke-gray-200 dark:stroke-slate-700"
              strokeWidth="1"
            />
          )
        })}

        {/* Axis spokes */}
        {data.map((_, i) => {
          const [x, y] = pointAt(i, 100)
          return (
            <line
              key={i}
              x1={center}
              y1={center}
              x2={x}
              y2={y}
              className="stroke-gray-200 dark:stroke-slate-700"
              strokeWidth="1"
            />
          )
        })}

        {/* Data polygon */}
        <polygon
          points={polygonPoints}
          fill="rgba(20, 184, 166, 0.18)"
          stroke="#0F766E"
          className="dark:stroke-teal-400"
          strokeWidth="2"
        />

        {/* Data points */}
        {data.map((d, i) => {
          const [x, y] = pointAt(i, d.Proficiency)
          return (
            <circle
              key={d.Domain}
              cx={x}
              cy={y}
              r="4"
              className="fill-teal-700 dark:fill-teal-400 stroke-white dark:stroke-slate-900"
              strokeWidth="1.5"
            />
          )
        })}

        {/* Labels */}
        {data.map((d, i) => {
          const [x, y] = pointAt(i, 122)
          const angle = angleFor(i)
          const cos = Math.cos(angle)
          const anchor = Math.abs(cos) < 0.2 ? 'middle' : cos > 0 ? 'start' : 'end'
          return (
            <text
              key={d.Domain}
              x={x}
              y={y}
              textAnchor={anchor}
              dominantBaseline="middle"
              className="fill-gray-600 dark:fill-slate-400 text-[10.5px] font-medium"
            >
              {d.Domain}
            </text>
          )
        })}
      </svg>
    </div>
  )
}
