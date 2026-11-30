import React from 'react'

export default function Logo({ className = 'w-8 h-8' }) {
  return (
    <svg
      viewBox="0 0 40 40"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-label="RoleMatch Logo"
    >
      <defs>
        <linearGradient id="rmGrad" x1="0" y1="0" x2="40" y2="40" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#0F172A" />
          <stop offset="55%" stopColor="#0F766E" />
          <stop offset="100%" stopColor="#10B981" />
        </linearGradient>
        <linearGradient id="rmAccent" x1="12" y1="10" x2="30" y2="30" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#FFFFFF" />
          <stop offset="100%" stopColor="#CCFBF1" />
        </linearGradient>
      </defs>

      <rect width="40" height="40" rx="11" fill="url(#rmGrad)" />

      {/* Outer precision ring */}
      <circle
        cx="20"
        cy="20"
        r="11.5"
        stroke="rgba(255,255,255,0.22)"
        strokeWidth="1.5"
      />

      {/* Interlocking match nodes */}
      <path
        d="M13 24.5L18.2 19.3L21.6 22.7L27.5 15.5"
        stroke="url(#rmAccent)"
        strokeWidth="2.6"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="13" cy="24.5" r="2.2" fill="#FFFFFF" />
      <circle cx="27.5" cy="15.5" r="2.6" fill="#5EEAD4" stroke="#FFFFFF" strokeWidth="1.2" />
    </svg>
  )
}
