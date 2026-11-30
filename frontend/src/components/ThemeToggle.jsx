import React from 'react'
import { Moon, Sun } from 'lucide-react'

export default function ThemeToggle({ isDark, onToggle }) {
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
      title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
      className={`relative inline-flex items-center w-14 h-7 rounded-full p-1 border transition-colors duration-300 cursor-pointer focus:outline-none focus:ring-2 focus:ring-teal-500/30 ${
        isDark
          ? 'bg-slate-800 border-slate-700'
          : 'bg-gray-100 border-gray-200 hover:bg-gray-200/70'
      }`}
    >
      {/* Background icons */}
      <Sun
        className={`w-3.5 h-3.5 absolute left-1.5 transition-all duration-300 ${
          isDark ? 'text-slate-500 scale-75 opacity-60' : 'text-amber-500 scale-90 opacity-0'
        }`}
      />
      <Moon
        className={`w-3.5 h-3.5 absolute right-1.5 transition-all duration-300 ${
          isDark ? 'text-teal-300 scale-90 opacity-0' : 'text-slate-400 scale-75 opacity-60'
        }`}
      />

      {/* Sliding thumb */}
      <span
        className={`w-5 h-5 rounded-full shadow-sm flex items-center justify-center transform transition-all duration-300 ease-[cubic-bezier(0.34,1.56,0.64,1)] ${
          isDark
            ? 'translate-x-7 bg-slate-950 text-teal-400 rotate-0'
            : 'translate-x-0 bg-white text-amber-500 rotate-0'
        }`}
      >
        {isDark ? (
          <Moon className="w-3 h-3 transition-transform duration-300 rotate-0" />
        ) : (
          <Sun className="w-3 h-3 transition-transform duration-300 rotate-0" />
        )}
      </span>
    </button>
  )
}
