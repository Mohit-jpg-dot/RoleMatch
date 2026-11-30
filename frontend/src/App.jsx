import React, { useEffect, useMemo, useState } from 'react'
import {
  Bookmark,
  Briefcase,
  ChevronDown,
  ChevronUp,
  Cpu,
  Download,
  FileText,
  GitCompare,
  MapPin,
  Plus,
  Search,
  SlidersHorizontal,
  Upload,
  X,
} from 'lucide-react'
import RadarChart from './components/RadarChart.jsx'
import LandingPage from './components/LandingPage.jsx'
import Logo from './components/Logo.jsx'
import ThemeToggle from './components/ThemeToggle.jsx'

const POPULAR_SKILLS = ['PyTorch', 'Kubernetes', 'AWS', 'React', 'FastAPI', 'Apache Spark']

const TARGET_ROLES = [
  'Machine Learning Engineer',
  'Senior ML Engineer',
  'Data Scientist',
  'Full Stack Developer',
  'Backend Software Engineer',
  'DevOps Engineer',
  'Data Engineer',
  'Cloud Infrastructure Architect',
  'Cybersecurity Analyst',
  'Product Manager - Technical',
  'QA Automation Engineer',
]

function tierStyle(tier) {
  if (tier === 'Top Match')
    return 'bg-emerald-50 text-emerald-800 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800'
  if (tier === 'Strong Match')
    return 'bg-sky-50 text-sky-800 border-sky-200 dark:bg-sky-950/60 dark:text-sky-300 dark:border-sky-800'
  if (tier === 'Moderate Match')
    return 'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800'
  return 'bg-rose-50 text-rose-800 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800'
}

function formatMoney(n) {
  return `$${Math.round(Number(n || 0) / 1000)}k`
}

export default function App() {
  const [activeTab, setActiveTab] = useState('home')
  const [isDark, setIsDark] = useState(() => {
    const saved = localStorage.getItem('rolematch-theme')
    if (saved) return saved === 'dark'
    return window.matchMedia?.('(prefers-color-scheme: dark)').matches ?? false
  })
  const [boot, setBoot] = useState(null)

  useEffect(() => {
    document.documentElement.classList.toggle('dark', isDark)
    localStorage.setItem('rolematch-theme', isDark ? 'dark' : 'light')
  }, [isDark])
  const [loadingBoot, setLoadingBoot] = useState(true)
  const [showModelModal, setShowModelModal] = useState(false)

  // Candidate state
  const [selectedPreset, setSelectedPreset] = useState('')
  const [inputMode, setInputMode] = useState('skills') // 'skills' | 'upload' | 'paste'
  const [skills, setSkills] = useState(['Python', 'SQL', 'Docker'])
  const [skillQuery, setSkillQuery] = useState('')
  const [experienceYears, setExperienceYears] = useState(2)
  const [targetRole, setTargetRole] = useState('')
  const [resumeText, setResumeText] = useState('')
  const [uploadedFileName, setUploadedFileName] = useState('')
  const [parsingResume, setParsingResume] = useState(false)

  // Filters & Weights
  const [filterType, setFilterType] = useState('All')
  const [filterCategory, setFilterCategory] = useState('All')
  const [filterLocation, setFilterLocation] = useState('All')
  const [minSalary, setMinSalary] = useState('')
  const [topK, setTopK] = useState(6)
  const [showWeights, setShowWeights] = useState(false)
  const [weights, setWeights] = useState({ skill: 0.45, nlp: 0.4, experience: 0.15 })

  // Results & Shortlist
  const [recommendations, setRecommendations] = useState([])
  const [matching, setMatching] = useState(false)
  const [hasSearched, setHasSearched] = useState(false)
  const [expandedJobs, setExpandedJobs] = useState({})
  const [savedIds, setSavedIds] = useState([])
  const [compareIds, setCompareIds] = useState([])

  // Skill Gap state
  const [gapRole, setGapRole] = useState('Machine Learning Engineer')
  const [gapData, setGapData] = useState(null)
  const [loadingGap, setLoadingGap] = useState(false)

  // Market & Explorer state
  const [analyticsData, setAnalyticsData] = useState(null)
  const [analyticsCat, setAnalyticsCat] = useState('All')
  const [allJobs, setAllJobs] = useState([])
  const [explorerQuery, setExplorerQuery] = useState('')
  const [explorerLevel, setExplorerLevel] = useState('All')
  const [explorerType, setExplorerType] = useState('All')

  // Bootstrap app data
  useEffect(() => {
    async function init() {
      try {
        const [bootRes, jobsRes] = await Promise.all([
          fetch('/api/bootstrap').then((r) => r.json()),
          fetch('/api/jobs').then((r) => r.json()),
        ])
        setBoot(bootRes)
        setAllJobs(jobsRes.jobs || [])
      } catch (err) {
        console.error('Failed to load initial data:', err)
      } finally {
        setLoadingBoot(false)
      }
    }
    init()
  }, [])

  // Run initial match once bootstrap is ready
  useEffect(() => {
    if (boot && !hasSearched) {
      runMatch()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [boot])

  // Load skill gap whenever tab is open or role/skills change
  useEffect(() => {
    if (activeTab === 'gap') {
      fetchSkillGap()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeTab, gapRole, skills])

  // Load analytics when Market tab is open or category changes
  useEffect(() => {
    if (activeTab === 'market') {
      fetch(`/api/analytics?category=${encodeURIComponent(analyticsCat)}`)
        .then((r) => r.json())
        .then(setAnalyticsData)
        .catch(console.error)
    }
  }, [activeTab, analyticsCat])

  async function runMatch(override = {}) {
    setMatching(true)
    try {
      const res = await fetch('/api/recommend', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          skills: override.skills ?? skills,
          experience_years: override.experienceYears ?? experienceYears,
          target_role: override.targetRole ?? targetRole,
          resume_text: override.resumeText ?? resumeText,
          filter_job_type: filterType,
          filter_category: filterCategory,
          filter_location: filterLocation,
          min_salary: minSalary ? Number(minSalary) : null,
          top_k: topK,
          weights,
        }),
      })
      const data = await res.json()
      setRecommendations(data.recommendations || [])
      setHasSearched(true)
    } catch (err) {
      console.error('Matching error:', err)
    } finally {
      setMatching(false)
    }
  }

  async function fetchSkillGap() {
    setLoadingGap(true)
    try {
      const res = await fetch('/api/skill-gap', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ skills, target_role: gapRole }),
      })
      const data = await res.json()
      setGapData(data)
    } catch (err) {
      console.error('Skill gap error:', err)
    } finally {
      setLoadingGap(false)
    }
  }

  async function handleFileUpload(file) {
    if (!file) return
    setParsingResume(true)
    setUploadedFileName(file.name)
    try {
      const buffer = await file.arrayBuffer()
      const bytes = new Uint8Array(buffer)
      let binary = ''
      for (let i = 0; i < bytes.byteLength; i++) {
        binary += String.fromCharCode(bytes[i])
      }
      const content_base64 = btoa(binary)

      const res = await fetch('/api/parse-resume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename: file.name, content_base64 }),
      })
      const data = await res.json()
      const nextSkills = data.skills || []
      const nextExp = data.experience_years ?? experienceYears
      const nextText = data.raw_text || ''
      setSkills(nextSkills)
      setExperienceYears(nextExp)
      setResumeText(nextText)
      await runMatch({ skills: nextSkills, experienceYears: nextExp, resumeText: nextText })
    } catch (err) {
      console.error('Resume parse error:', err)
    } finally {
      setParsingResume(false)
    }
  }

  async function handleExtractFromText() {
    if (!resumeText.trim()) return
    setParsingResume(true)
    try {
      const res = await fetch('/api/parse-resume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: resumeText }),
      })
      const data = await res.json()
      const merged = Array.from(new Set([...skills, ...(data.skills || [])]))
      const nextExp = data.experience_years || experienceYears
      setSkills(merged)
      setExperienceYears(nextExp)
      await runMatch({ skills: merged, experienceYears: nextExp, resumeText })
    } finally {
      setParsingResume(false)
    }
  }

  function handlePresetChange(name) {
    setSelectedPreset(name)
    if (!name) {
      setSkills(['Python', 'SQL', 'Docker'])
      setExperienceYears(2)
      setTargetRole('')
      setResumeText('')
      setUploadedFileName('')
      return
    }
    const candidate = (boot?.sample_candidates || []).find((c) => c.name === name)
    if (!candidate) return
    setSkills(candidate.skills || [])
    setExperienceYears(candidate.experience_years ?? 2)
    setTargetRole(candidate.target_role || '')
    setResumeText(candidate.resume_summary || '')
    runMatch({
      skills: candidate.skills || [],
      experienceYears: candidate.experience_years ?? 2,
      targetRole: candidate.target_role || '',
      resumeText: candidate.resume_summary || '',
    })
  }

  function addSkill(s) {
    if (!skills.includes(s)) {
      setSkills([...skills, s])
    }
    setSkillQuery('')
  }

  function removeSkill(s) {
    setSkills(skills.filter((item) => item !== s))
  }

  function toggleSaved(jobId) {
    setSavedIds((prev) =>
      prev.includes(jobId) ? prev.filter((id) => id !== jobId) : [...prev, jobId],
    )
  }

  function toggleCompare(jobId) {
    setCompareIds((prev) => {
      if (prev.includes(jobId)) return prev.filter((id) => id !== jobId)
      if (prev.length >= 3) return prev
      return [...prev, jobId]
    })
  }

  function exportReport() {
    const lines = [
      'ROLEMATCH — CAREER RECOMMENDATION REPORT',
      `Generated: ${new Date().toISOString().slice(0, 10)}`,
      `Skills: ${skills.join(', ')}`,
      `Experience: ${experienceYears} years`,
      '',
      'TOP MATCHED ROLES:',
      ...recommendations.map(
        (j) =>
          `- ${j.job_title} at ${j.company} (${j.match_percentage}% Match)\n` +
          `  ${j.location} · ${j.job_type} · $${j.salary_min.toLocaleString()}–$${j.salary_max.toLocaleString()}\n` +
          `  Matched: ${j.matched_skills.join(', ') || 'None'}\n` +
          `  Missing: ${j.missing_skills.join(', ') || 'None'}\n`,
      ),
    ]
    const blob = new Blob([lines.join('\n')], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'rolematch_report.txt'
    a.click()
    URL.revokeObjectURL(url)
  }

  const filteredSkillSuggestions = useMemo(() => {
    const q = skillQuery.trim().toLowerCase()
    if (!q) return []
    return (boot?.canonical_skills || [])
      .filter((s) => s.toLowerCase().includes(q) && !skills.includes(s))
      .slice(0, 8)
  }, [skillQuery, boot, skills])

  const normalizedWeights = useMemo(() => {
    const sum = weights.skill + weights.nlp + weights.experience || 1
    return {
      skill: Math.round((weights.skill / sum) * 100),
      nlp: Math.round((weights.nlp / sum) * 100),
      experience: Math.round((weights.experience / sum) * 100),
    }
  }, [weights])

  const savedJobs = useMemo(
    () => allJobs.filter((j) => savedIds.includes(j.job_id)),
    [allJobs, savedIds],
  )

  const compareJobs = useMemo(
    () => allJobs.filter((j) => compareIds.includes(j.job_id)),
    [allJobs, compareIds],
  )

  const explorerJobs = useMemo(() => {
    const q = explorerQuery.trim().toLowerCase()
    return allJobs.filter((j) => {
      if (explorerLevel !== 'All' && j.experience_level !== explorerLevel) return false
      if (explorerType !== 'All' && j.job_type !== explorerType) return false
      if (q) {
        const hay = `${j.job_title} ${j.company} ${j.required_skills_clean} ${j.location}`.toLowerCase()
        if (!hay.includes(q)) return false
      }
      return true
    })
  }, [allJobs, explorerQuery, explorerLevel, explorerType])

  if (loadingBoot) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#FAFAFA] dark:bg-[#0B0F17]">
        <div className="text-sm text-gray-500 dark:text-slate-400 font-medium">
          Loading RoleMatch engine...
        </div>
      </div>
    )
  }

  const meta = boot?.model_metadata || {}
  const summary = boot?.summary || {}

  return (
    <div className="min-h-screen bg-[#FAFAFA] dark:bg-[#0B0F17] text-[#111827] dark:text-slate-100 theme-transition">
      {/* Top Navigation */}
      <header className="sticky top-0 z-30 bg-white/90 dark:bg-slate-900/85 backdrop-blur border-b border-gray-200 dark:border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-15 flex items-center justify-between gap-4">
          <button
            onClick={() => setActiveTab('home')}
            className="flex items-center gap-2.5 text-left cursor-pointer group"
          >
            <Logo className="w-8 h-8 transition-transform duration-200 group-hover:scale-105" />
            <span className="font-semibold tracking-tight text-gray-900 dark:text-white">RoleMatch</span>
            <span className="hidden md:inline-block text-xs text-gray-400 dark:text-slate-500 pl-2 border-l border-gray-200 dark:border-slate-800">
              Resume Screening &amp; Recommendation
            </span>
          </button>

          <nav className="flex items-center gap-1 bg-gray-100 dark:bg-slate-800/80 p-1 rounded-lg">
            {[
              { id: 'home', label: 'Home' },
              { id: 'match', label: 'Match' },
              { id: 'gap', label: 'Skill Gap' },
              {
                id: 'shortlist',
                label: 'Shortlist',
                count: savedIds.length + compareIds.length,
              },
              { id: 'market', label: 'Market' },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`px-3.5 py-1.5 rounded-md text-sm font-medium transition-colors flex items-center gap-1.5 cursor-pointer ${
                  activeTab === tab.id
                    ? 'bg-white dark:bg-slate-900 text-gray-900 dark:text-white shadow-xs'
                    : 'text-gray-600 dark:text-slate-400 hover:text-gray-900 dark:hover:text-white'
                }`}
              >
                <span>{tab.label}</span>
                {tab.count > 0 && (
                  <span className="font-mono-num text-[11px] bg-teal-50 dark:bg-teal-950/70 text-teal-700 dark:text-teal-300 border border-teal-200 dark:border-teal-800 px-1.5 py-0.2 rounded-full">
                    {tab.count}
                  </span>
                )}
              </button>
            ))}
          </nav>

          <div className="flex items-center gap-2.5">
            <button
              onClick={() => setShowModelModal(true)}
              className="hidden sm:inline-flex items-center gap-2 text-xs font-medium text-gray-600 dark:text-slate-300 hover:text-gray-900 dark:hover:text-white bg-gray-50 dark:bg-slate-800 hover:bg-gray-100 dark:hover:bg-slate-700 border border-gray-200 dark:border-slate-700 rounded-full px-3 py-1.5 transition-colors cursor-pointer"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-teal-600 dark:bg-teal-400" />
              <span>Trained Model</span>
              <span className="font-mono-num text-gray-400 dark:text-slate-500">· {meta.num_jobs || summary.total_jobs} roles</span>
            </button>

            <ThemeToggle isDark={isDark} onToggle={() => setIsDark((d) => !d)} />
          </div>
        </div>
      </header>

      {/* Landing Page (full-bleed) */}
      {activeTab === 'home' && (
        <LandingPage
          summary={summary}
          meta={meta}
          onNavigate={setActiveTab}
          onOpenModel={() => setShowModelModal(true)}
        />
      )}

      {/* Main Content */}
      {activeTab !== 'home' && (
      <main className="max-w-7xl mx-auto px-4 sm:px-6 py-7">
        {/* TAB 1: MATCH */}
        {activeTab === 'match' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            {/* Left Sidebar Panel */}
            <aside className="lg:col-span-4 space-y-4">
              <div className="bg-white border border-gray-200 rounded-xl p-5 space-y-5">
                <div className="flex items-center justify-between">
                  <h2 className="text-sm font-semibold text-gray-900">Candidate Profile</h2>
                  <select
                    value={selectedPreset}
                    onChange={(e) => handlePresetChange(e.target.value)}
                    className="text-xs border border-gray-200 rounded-md px-2 py-1 bg-gray-50 text-gray-700 focus:outline-none focus:ring-2 focus:ring-teal-600/20 focus:border-teal-600"
                  >
                    <option value="">Sample profiles...</option>
                    {(boot?.sample_candidates || []).map((c) => (
                      <option key={c.name} value={c.name}>
                        {c.name} ({c.experience_years}y)
                      </option>
                    ))}
                  </select>
                </div>

                {/* Mode Switcher */}
                <div className="grid grid-cols-3 gap-1 bg-gray-100 p-1 rounded-lg text-xs font-medium">
                  {[
                    { id: 'skills', label: 'Skills' },
                    { id: 'upload', label: 'Resume' },
                    { id: 'paste', label: 'Paste Text' },
                  ].map((m) => (
                    <button
                      key={m.id}
                      onClick={() => setInputMode(m.id)}
                      className={`py-1.5 rounded-md transition-colors cursor-pointer ${
                        inputMode === m.id
                          ? 'bg-white text-gray-900 shadow-xs'
                          : 'text-gray-600 hover:text-gray-900'
                      }`}
                    >
                      {m.label}
                    </button>
                  ))}
                </div>

                {/* Input Mode Body */}
                {inputMode === 'upload' && (
                  <div className="space-y-2">
                    <label className="flex flex-col items-center justify-center border border-dashed border-gray-300 rounded-lg p-5 bg-gray-50/70 hover:bg-gray-50 cursor-pointer transition-colors text-center">
                      <Upload className="w-5 h-5 text-gray-400 mb-2" />
                      <span className="text-xs font-medium text-gray-700">
                        {parsingResume
                          ? 'Parsing resume...'
                          : uploadedFileName || 'Drop PDF or TXT resume here'}
                      </span>
                      <span className="text-[11px] text-gray-400 mt-1">
                        Automatically extracts skills &amp; experience
                      </span>
                      <input
                        type="file"
                        accept=".pdf,.txt"
                        className="hidden"
                        onChange={(e) => handleFileUpload(e.target.files?.[0])}
                      />
                    </label>
                  </div>
                )}

                {inputMode === 'paste' && (
                  <div className="space-y-2">
                    <textarea
                      value={resumeText}
                      onChange={(e) => setResumeText(e.target.value)}
                      rows={4}
                      placeholder="Paste resume summary or experience..."
                      className="w-full text-xs border border-gray-200 rounded-lg p-3 focus:outline-none focus:ring-2 focus:ring-teal-600/20 focus:border-teal-600 resize-none"
                    />
                    <button
                      onClick={handleExtractFromText}
                      disabled={parsingResume || !resumeText.trim()}
                      className="w-full py-1.5 text-xs font-medium rounded-md bg-gray-900 text-white hover:bg-gray-800 disabled:opacity-40 cursor-pointer"
                    >
                      {parsingResume ? 'Extracting...' : 'Extract Skills & Match'}
                    </button>
                  </div>
                )}

                {/* Skill Picker (always visible so user can inspect/edit parsed skills) */}
                <div className="space-y-2.5">
                  <div className="flex items-center justify-between">
                    <label className="text-xs font-medium text-gray-700">
                      Skills ({skills.length})
                    </label>
                    {skills.length > 0 && (
                      <button
                        onClick={() => setSkills([])}
                        className="text-[11px] text-gray-400 hover:text-gray-600 cursor-pointer"
                      >
                        Clear
                      </button>
                    )}
                  </div>

                  <div className="relative">
                    <Search className="w-3.5 h-3.5 text-gray-400 absolute left-3 top-2.5" />
                    <input
                      type="text"
                      value={skillQuery}
                      onChange={(e) => setSkillQuery(e.target.value)}
                      placeholder="Add skill (e.g. PyTorch, Docker)..."
                      className="w-full text-xs pl-8 pr-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-600/20 focus:border-teal-600"
                    />
                    {filteredSkillSuggestions.length > 0 && (
                      <div className="absolute z-20 left-0 right-0 mt-1 bg-white border border-gray-200 rounded-lg shadow-lg py-1 max-h-44 overflow-auto">
                        {filteredSkillSuggestions.map((s) => (
                          <button
                            key={s}
                            onClick={() => addSkill(s)}
                            className="w-full text-left px-3 py-1.5 text-xs text-gray-700 hover:bg-teal-50 hover:text-teal-800 cursor-pointer"
                          >
                            + {s}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  <div className="flex flex-wrap gap-1.5">
                    {skills.map((s) => (
                      <span
                        key={s}
                        className="inline-flex items-center gap-1 text-xs font-medium bg-gray-100 text-gray-800 px-2.5 py-1 rounded-md"
                      >
                        {s}
                        <button
                          onClick={() => removeSkill(s)}
                          className="text-gray-400 hover:text-gray-700 cursor-pointer"
                        >
                          <X className="w-3 h-3" />
                        </button>
                      </span>
                    ))}
                  </div>

                  <div className="pt-1">
                    <div className="text-[11px] text-gray-400 mb-1.5">Quick add</div>
                    <div className="flex flex-wrap gap-1.5">
                      {POPULAR_SKILLS.filter((s) => !skills.includes(s)).map((s) => (
                        <button
                          key={s}
                          onClick={() => addSkill(s)}
                          className="text-[11px] text-gray-600 hover:text-teal-700 border border-gray-200 hover:border-teal-300 bg-white px-2 py-0.5 rounded-md transition-colors cursor-pointer"
                        >
                          + {s}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Experience & Target Role */}
                <div className="space-y-3 pt-2 border-t border-gray-100">
                  <div>
                    <div className="flex justify-between text-xs mb-1">
                      <span className="font-medium text-gray-700">Experience</span>
                      <span className="font-mono-num text-gray-900 font-semibold">
                        {experienceYears} yrs
                      </span>
                    </div>
                    <input
                      type="range"
                      min="0"
                      max="20"
                      value={experienceYears}
                      onChange={(e) => setExperienceYears(Number(e.target.value))}
                      className="w-full accent-teal-700 cursor-pointer"
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-medium text-gray-700 mb-1">
                      Target Role
                    </label>
                    <input
                      type="text"
                      value={targetRole}
                      onChange={(e) => setTargetRole(e.target.value)}
                      placeholder="e.g. Machine Learning Engineer"
                      className="w-full text-xs px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-600/20 focus:border-teal-600"
                    />
                  </div>
                </div>

                {/* Filters */}
                <div className="space-y-2.5 pt-2 border-t border-gray-100">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-semibold text-gray-900">Filters</span>
                    <button
                      onClick={() => setShowWeights((v) => !v)}
                      className="inline-flex items-center gap-1 text-[11px] text-gray-500 hover:text-gray-800 cursor-pointer"
                    >
                      <SlidersHorizontal className="w-3 h-3" />
                      Weights ({normalizedWeights.skill}/{normalizedWeights.nlp}/{normalizedWeights.experience})
                    </button>
                  </div>

                  <div className="grid grid-cols-2 gap-2">
                    <select
                      value={filterType}
                      onChange={(e) => setFilterType(e.target.value)}
                      className="text-xs border border-gray-200 rounded-lg px-2.5 py-2 bg-white text-gray-700"
                    >
                      {(boot?.filters?.job_types || ['All']).map((t) => (
                        <option key={t} value={t}>
                          {t === 'All' ? 'All Arrangements' : t}
                        </option>
                      ))}
                    </select>

                    <select
                      value={filterLocation}
                      onChange={(e) => setFilterLocation(e.target.value)}
                      className="text-xs border border-gray-200 rounded-lg px-2.5 py-2 bg-white text-gray-700"
                    >
                      {(boot?.filters?.locations || ['All']).map((l) => (
                        <option key={l} value={l}>
                          {l === 'All' ? 'All Locations' : l}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="grid grid-cols-2 gap-2">
                    <select
                      value={filterCategory}
                      onChange={(e) => setFilterCategory(e.target.value)}
                      className="text-xs border border-gray-200 rounded-lg px-2.5 py-2 bg-white text-gray-700"
                    >
                      {(boot?.filters?.categories || ['All']).map((c) => (
                        <option key={c} value={c}>
                          {c === 'All' ? 'All Domains' : c}
                        </option>
                      ))}
                    </select>

                    <input
                      type="number"
                      step="10000"
                      min="0"
                      value={minSalary}
                      onChange={(e) => setMinSalary(e.target.value)}
                      placeholder="Min salary ($)"
                      className="text-xs border border-gray-200 rounded-lg px-2.5 py-2 bg-white text-gray-700"
                    />
                  </div>

                  {showWeights && (
                    <div className="bg-gray-50 border border-gray-200 rounded-lg p-3 space-y-2 text-xs">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Skill Overlap</span>
                        <span className="font-mono-num font-medium">{normalizedWeights.skill}%</span>
                      </div>
                      <input
                        type="range"
                        min="0"
                        max="1"
                        step="0.05"
                        value={weights.skill}
                        onChange={(e) => setWeights({ ...weights, skill: Number(e.target.value) })}
                        className="w-full accent-teal-700"
                      />
                      <div className="flex justify-between">
                        <span className="text-gray-600">TF-IDF Semantic NLP</span>
                        <span className="font-mono-num font-medium">{normalizedWeights.nlp}%</span>
                      </div>
                      <input
                        type="range"
                        min="0"
                        max="1"
                        step="0.05"
                        value={weights.nlp}
                        onChange={(e) => setWeights({ ...weights, nlp: Number(e.target.value) })}
                        className="w-full accent-teal-700"
                      />
                      <div className="flex justify-between">
                        <span className="text-gray-600">Experience Fit</span>
                        <span className="font-mono-num font-medium">{normalizedWeights.experience}%</span>
                      </div>
                      <input
                        type="range"
                        min="0"
                        max="1"
                        step="0.05"
                        value={weights.experience}
                        onChange={(e) =>
                          setWeights({ ...weights, experience: Number(e.target.value) })
                        }
                        className="w-full accent-teal-700"
                      />
                    </div>
                  )}

                  <div className="flex items-center justify-between text-xs text-gray-500 pt-1">
                    <span>Results limit</span>
                    <select
                      value={topK}
                      onChange={(e) => setTopK(Number(e.target.value))}
                      className="border border-gray-200 rounded px-2 py-1 bg-white text-gray-700 font-mono-num"
                    >
                      {[4, 6, 10, 15, 20].map((k) => (
                        <option key={k} value={k}>
                          {k} roles
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                <button
                  onClick={() => runMatch()}
                  disabled={matching}
                  className="w-full py-2.5 rounded-lg bg-[#0F766E] hover:bg-[#0D655E] text-white text-sm font-medium transition-colors disabled:opacity-50 cursor-pointer"
                >
                  {matching ? 'Matching...' : 'Find Matching Roles'}
                </button>
              </div>
            </aside>

            {/* Right Results Column */}
            <section className="lg:col-span-8 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3 bg-white border border-gray-200 rounded-xl px-5 py-3.5">
                <div className="text-sm text-gray-600">
                  Showing{' '}
                  <span className="font-mono-num font-semibold text-gray-900">
                    {recommendations.length}
                  </span>{' '}
                  ranked roles
                  {recommendations[0] && (
                    <span>
                      {' '}
                      · Top fit{' '}
                      <span className="font-mono-num font-semibold text-teal-700">
                        {recommendations[0].match_percentage}%
                      </span>
                    </span>
                  )}
                </div>
                {recommendations.length > 0 && (
                  <button
                    onClick={exportReport}
                    className="inline-flex items-center gap-1.5 text-xs font-medium text-gray-700 hover:text-gray-900 border border-gray-200 rounded-lg px-3 py-1.5 hover:bg-gray-50 cursor-pointer"
                  >
                    <Download className="w-3.5 h-3.5" />
                    Export Report
                  </button>
                )}
              </div>

              {recommendations.length === 0 ? (
                <div className="bg-white border border-gray-200 rounded-xl p-10 text-center">
                  <p className="text-sm font-medium text-gray-700">No matching roles found</p>
                  <p className="text-xs text-gray-500 mt-1">
                    Try broadening your location, domain, or minimum salary filters.
                  </p>
                </div>
              ) : (
                recommendations.map((job) => {
                  const isSaved = savedIds.includes(job.job_id)
                  const isCompared = compareIds.includes(job.job_id)
                  const isExpanded = !!expandedJobs[job.job_id]

                  return (
                    <article
                      key={job.job_id}
                      className="bg-white border border-gray-200 hover:border-gray-300 rounded-xl p-5 transition-colors space-y-4"
                    >
                      {/* Card Header */}
                      <div className="flex flex-wrap items-start justify-between gap-3">
                        <div>
                          <h3 className="text-base font-semibold text-gray-900">
                            {job.job_title}{' '}
                            <span className="font-normal text-gray-500">· {job.company}</span>
                          </h3>
                          <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-gray-500 mt-1.5">
                            <span className="inline-flex items-center gap-1">
                              <MapPin className="w-3.5 h-3.5 text-gray-400" />
                              {job.location}
                            </span>
                            <span className="inline-flex items-center gap-1">
                              <Briefcase className="w-3.5 h-3.5 text-gray-400" />
                              {job.job_type} · {job.experience_level} ({job.min_experience_years}+ yrs)
                            </span>
                            <span className="font-mono-num text-gray-700 font-medium">
                              ${job.salary_min.toLocaleString()}–${job.salary_max.toLocaleString()}
                            </span>
                          </div>
                        </div>

                        <span
                          className={`font-mono-num text-xs font-semibold px-3 py-1 rounded-md border ${tierStyle(
                            job.match_tier,
                          )}`}
                        >
                          {job.match_percentage}% · {job.match_tier}
                        </span>
                      </div>

                      {/* Alignment Reason */}
                      <p className="text-xs text-gray-600 bg-gray-50 border-l-2 border-teal-600 pl-3 py-2 rounded-r-md">
                        {job.recommendation_reason}
                      </p>

                      {/* Matched & Missing Skills */}
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div>
                          <div className="text-[11px] font-semibold uppercase tracking-wider text-gray-400 mb-1.5">
                            Matched Skills
                          </div>
                          <div className="flex flex-wrap gap-1.5">
                            {job.matched_skills.length > 0 ? (
                              job.matched_skills.map((s) => (
                                <span
                                  key={s}
                                  className="text-xs font-medium bg-emerald-50 text-emerald-800 border border-emerald-200 px-2 py-0.5 rounded-md"
                                >
                                  {s}
                                </span>
                              ))
                            ) : (
                              <span className="text-xs text-gray-400">None matched yet</span>
                            )}
                          </div>
                        </div>

                        <div>
                          <div className="text-[11px] font-semibold uppercase tracking-wider text-gray-400 mb-1.5">
                            Missing Required Skills
                          </div>
                          <div className="flex flex-wrap gap-1.5">
                            {job.missing_skills.length > 0 ? (
                              job.missing_skills.map((s) => (
                                <span
                                  key={s}
                                  className="text-xs font-medium bg-rose-50 text-rose-800 border border-rose-200 px-2 py-0.5 rounded-md"
                                >
                                  {s}
                                </span>
                              ))
                            ) : (
                              <span className="text-xs font-medium bg-emerald-50 text-emerald-800 border border-emerald-200 px-2 py-0.5 rounded-md">
                                All required skills met
                              </span>
                            )}
                          </div>
                        </div>
                      </div>

                      {/* Card Footer */}
                      <div className="pt-3 border-t border-gray-100 flex flex-wrap items-center justify-between gap-3">
                        <div className="font-mono-num text-[11px] text-gray-500 flex flex-wrap gap-3">
                          <span>Skills {job.skill_score}%</span>
                          <span>NLP {job.nlp_score}%</span>
                          <span>Exp {job.exp_score}%</span>
                          <span className="text-gray-400">{job.job_id}</span>
                        </div>

                        <div className="flex items-center gap-2">
                          <button
                            onClick={() => toggleSaved(job.job_id)}
                            className={`inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1.5 rounded-md border transition-colors cursor-pointer ${
                              isSaved
                                ? 'bg-teal-50 text-teal-800 border-teal-200'
                                : 'bg-white text-gray-700 border-gray-200 hover:bg-gray-50'
                            }`}
                          >
                            <Bookmark className="w-3.5 h-3.5" />
                            {isSaved ? 'Saved' : 'Save'}
                          </button>

                          <button
                            onClick={() => toggleCompare(job.job_id)}
                            className={`inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1.5 rounded-md border transition-colors cursor-pointer ${
                              isCompared
                                ? 'bg-gray-900 text-white border-gray-900'
                                : 'bg-white text-gray-700 border-gray-200 hover:bg-gray-50'
                            }`}
                          >
                            <GitCompare className="w-3.5 h-3.5" />
                            {isCompared ? 'Comparing' : 'Compare'}
                          </button>

                          <button
                            onClick={() =>
                              setExpandedJobs((p) => ({ ...p, [job.job_id]: !p[job.job_id] }))
                            }
                            className="inline-flex items-center gap-1 text-xs font-medium text-gray-600 hover:text-gray-900 px-2 py-1.5 cursor-pointer"
                          >
                            Details
                            {isExpanded ? (
                              <ChevronUp className="w-3.5 h-3.5" />
                            ) : (
                              <ChevronDown className="w-3.5 h-3.5" />
                            )}
                          </button>
                        </div>
                      </div>

                      {isExpanded && (
                        <div className="text-xs text-gray-600 leading-relaxed bg-gray-50 rounded-lg p-3.5 border border-gray-100">
                          {job.job_description}
                        </div>
                      )}
                    </article>
                  )
                })
              )}
            </section>
          </div>
        )}

        {/* TAB 2: SKILL GAP */}
        {activeTab === 'gap' && (
          <div className="space-y-6">
            <div className="bg-white border border-gray-200 rounded-xl p-5 flex flex-wrap items-center justify-between gap-4">
              <div>
                <h2 className="text-base font-semibold text-gray-900">
                  Skill Gap &amp; Competency Plan
                </h2>
                <p className="text-xs text-gray-500 mt-0.5">
                  Benchmark your current skill set against market requirements for a target role.
                </p>
              </div>
              <div className="flex items-center gap-3">
                <select
                  value={gapRole}
                  onChange={(e) => setGapRole(e.target.value)}
                  className="text-sm border border-gray-200 rounded-lg px-3 py-2 bg-white text-gray-800 font-medium"
                >
                  {TARGET_ROLES.map((r) => (
                    <option key={r} value={r}>
                      {r}
                    </option>
                  ))}
                </select>
                {gapData?.gap && (
                  <div className="bg-teal-50 border border-teal-200 rounded-lg px-3.5 py-2 text-right">
                    <div className="text-[10px] uppercase tracking-wider font-semibold text-teal-700">
                      Market Coverage
                    </div>
                    <div className="font-mono-num text-sm font-bold text-teal-900">
                      {gapData.gap.market_coverage_percentage}% ({gapData.gap.jobs_analyzed} roles)
                    </div>
                  </div>
                )}
              </div>
            </div>

            {loadingGap && !gapData ? (
              <div className="text-sm text-gray-500">Analyzing skill gap...</div>
            ) : (
              gapData && (
                <>
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <div className="bg-white border border-gray-200 rounded-xl p-5">
                      <h3 className="text-sm font-semibold text-gray-900 mb-3">
                        Competency Balance
                      </h3>
                      <RadarChart data={gapData.radar || []} />
                    </div>

                    <div className="bg-white border border-gray-200 rounded-xl p-5 space-y-3">
                      <h3 className="text-sm font-semibold text-gray-900">
                        Covered Skills ({gapData.gap.possessed_skills.length})
                      </h3>
                      {gapData.gap.possessed_skills.length === 0 ? (
                        <p className="text-xs text-gray-500">
                          None of your selected skills appear in the core requirements for {gapRole}.
                        </p>
                      ) : (
                        <div className="space-y-2.5 max-h-[290px] overflow-auto pr-1">
                          {gapData.gap.possessed_skills.map((s) => (
                            <div key={s.skill} className="space-y-1">
                              <div className="flex justify-between text-xs">
                                <span className="font-medium text-gray-800">{s.skill}</span>
                                <span className="font-mono-num text-gray-500">
                                  {s.demand_percentage}% of postings
                                </span>
                              </div>
                              <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden">
                                <div
                                  className="h-full bg-teal-600 rounded-full"
                                  style={{ width: `${Math.min(100, s.demand_percentage)}%` }}
                                />
                              </div>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="bg-white border border-gray-200 rounded-xl p-5">
                    <h3 className="text-sm font-semibold text-gray-900 mb-1">
                      Prioritized Learning Roadmap
                    </h3>
                    <p className="text-xs text-gray-500 mb-4">
                      Highest-demand missing skills for {gapRole}.
                    </p>
                    {gapData.learning_path.length === 0 ? (
                      <div className="text-xs text-emerald-800 bg-emerald-50 border border-emerald-200 rounded-lg p-3">
                        You already cover 100% of the top requested skills for this role.
                      </div>
                    ) : (
                      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
                        {gapData.learning_path.map((item) => (
                          <div
                            key={item.skill}
                            className="border border-gray-200 rounded-lg p-4 space-y-2 bg-gray-50/40"
                          >
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-semibold text-sm text-gray-900">
                                {item.skill}
                              </span>
                              <span className="text-[11px] font-medium bg-teal-50 text-teal-800 border border-teal-200 px-2 py-0.5 rounded">
                                {item.badge}
                              </span>
                            </div>
                            <div className="text-xs text-gray-500">
                              {item.est_time} · {item.difficulty}
                            </div>
                            <div className="text-xs font-medium text-teal-700">{item.resource}</div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </>
              )
            )}
          </div>
        )}

        {/* TAB 3: SHORTLIST & COMPARE */}
        {activeTab === 'shortlist' && (
          <div className="space-y-6">
            {/* Side-by-side comparison */}
            <div className="bg-white border border-gray-200 rounded-xl p-5">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="text-base font-semibold text-gray-900">
                    Side-by-Side Comparison ({compareJobs.length}/3)
                  </h2>
                  <p className="text-xs text-gray-500">
                    Select up to 3 roles from Match to compare compensation and requirements.
                  </p>
                </div>
              </div>

              {compareJobs.length === 0 ? (
                <div className="text-xs text-gray-500 bg-gray-50 border border-gray-100 rounded-lg p-6 text-center">
                  No roles selected for comparison yet. Click Compare on any job card.
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {compareJobs.map((job) => (
                    <div
                      key={job.job_id}
                      className="border border-gray-200 rounded-xl p-4 space-y-3 bg-gray-50/30"
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <div className="font-semibold text-sm text-gray-900">{job.job_title}</div>
                          <div className="text-xs font-medium text-teal-700">{job.company}</div>
                        </div>
                        <button
                          onClick={() => toggleCompare(job.job_id)}
                          className="text-gray-400 hover:text-gray-700 cursor-pointer"
                        >
                          <X className="w-4 h-4" />
                        </button>
                      </div>

                      <div className="divide-y divide-gray-100 text-xs">
                        <div className="py-1.5 flex justify-between">
                          <span className="text-gray-500">Salary</span>
                          <span className="font-mono-num font-semibold text-gray-900">
                            {formatMoney(job.salary_min)}–{formatMoney(job.salary_max)}
                          </span>
                        </div>
                        <div className="py-1.5 flex justify-between">
                          <span className="text-gray-500">Location</span>
                          <span className="text-gray-800">{job.location}</span>
                        </div>
                        <div className="py-1.5 flex justify-between">
                          <span className="text-gray-500">Arrangement</span>
                          <span className="text-gray-800">{job.job_type}</span>
                        </div>
                        <div className="py-1.5 flex justify-between">
                          <span className="text-gray-500">Seniority</span>
                          <span className="text-gray-800">
                            {job.experience_level} ({job.min_experience_years}+ yrs)
                          </span>
                        </div>
                        <div className="py-1.5 flex justify-between">
                          <span className="text-gray-500">Domain</span>
                          <span className="text-gray-800">{job.category}</span>
                        </div>
                      </div>

                      <div>
                        <div className="text-[11px] font-semibold uppercase tracking-wider text-gray-400 mb-1.5">
                          Required Skills
                        </div>
                        <div className="flex flex-wrap gap-1">
                          {String(job.required_skills_clean)
                            .split(',')
                            .map((s) => s.trim())
                            .filter(Boolean)
                            .map((s) => (
                              <span
                                key={s}
                                className="text-[11px] bg-white border border-gray-200 text-gray-700 px-2 py-0.5 rounded"
                              >
                                {s}
                              </span>
                            ))}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Saved Shortlist */}
            <div className="bg-white border border-gray-200 rounded-xl p-5">
              <h2 className="text-base font-semibold text-gray-900 mb-1">
                Saved Roles ({savedJobs.length})
              </h2>
              <p className="text-xs text-gray-500 mb-4">Bookmarked roles from your session.</p>

              {savedJobs.length === 0 ? (
                <div className="text-xs text-gray-500 bg-gray-50 border border-gray-100 rounded-lg p-6 text-center">
                  No saved roles yet. Click Save on any job card in Match.
                </div>
              ) : (
                <div className="space-y-3">
                  {savedJobs.map((job) => (
                    <div
                      key={job.job_id}
                      className="border border-gray-200 rounded-lg p-4 flex flex-wrap items-center justify-between gap-3"
                    >
                      <div>
                        <div className="font-semibold text-sm text-gray-900">
                          {job.job_title}{' '}
                          <span className="font-normal text-gray-500">· {job.company}</span>
                        </div>
                        <div className="text-xs text-gray-500 mt-1">
                          {job.location} · {job.job_type} ·{' '}
                          <span className="font-mono-num text-gray-700">
                            ${job.salary_min.toLocaleString()}–${job.salary_max.toLocaleString()}
                          </span>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => toggleCompare(job.job_id)}
                          className="text-xs font-medium border border-gray-200 rounded-md px-2.5 py-1.5 hover:bg-gray-50 cursor-pointer"
                        >
                          {compareIds.includes(job.job_id) ? 'Comparing' : '+ Compare'}
                        </button>
                        <button
                          onClick={() => toggleSaved(job.job_id)}
                          className="text-xs font-medium text-rose-700 border border-rose-200 bg-rose-50 rounded-md px-2.5 py-1.5 hover:bg-rose-100 cursor-pointer"
                        >
                          Remove
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* TAB 4: MARKET & EXPLORER */}
        {activeTab === 'market' && (
          <div className="space-y-6">
            {/* KPI Row */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              {[
                { label: 'Active Postings', value: summary.total_jobs },
                { label: 'Hiring Companies', value: summary.total_companies },
                {
                  label: 'Avg Salary Band',
                  value: `${formatMoney(summary.avg_min_salary)}–${formatMoney(summary.avg_max_salary)}`,
                },
                { label: 'Remote Share', value: `${summary.remote_pct}%` },
              ].map((kpi) => (
                <div key={kpi.label} className="bg-white border border-gray-200 rounded-xl p-4">
                  <div className="text-xs text-gray-500">{kpi.label}</div>
                  <div className="font-mono-num text-xl font-bold text-gray-900 mt-1">
                    {kpi.value}
                  </div>
                </div>
              ))}
            </div>

            {/* Analytics Charts */}
            {analyticsData && (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Top Skills */}
                <div className="bg-white border border-gray-200 rounded-xl p-5 space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <h3 className="text-sm font-semibold text-gray-900">Top In-Demand Skills</h3>
                    <select
                      value={analyticsCat}
                      onChange={(e) => setAnalyticsCat(e.target.value)}
                      className="text-xs border border-gray-200 rounded-md px-2.5 py-1 bg-white text-gray-700"
                    >
                      {(boot?.filters?.categories || ['All']).map((c) => (
                        <option key={c} value={c}>
                          {c}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="space-y-2.5">
                    {analyticsData.top_skills.map((row) => {
                      const maxCount = analyticsData.top_skills[0]?.['Job Postings'] || 1
                      const pct = Math.round((row['Job Postings'] / maxCount) * 100)
                      return (
                        <div key={row.Skill} className="space-y-1">
                          <div className="flex justify-between text-xs">
                            <span className="font-medium text-gray-800">{row.Skill}</span>
                            <span className="font-mono-num text-gray-500">
                              {row['Job Postings']} ({row.Percentage}%)
                            </span>
                          </div>
                          <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                            <div
                              className="h-full bg-teal-700 rounded-full"
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                        </div>
                      )
                    })}
                  </div>
                </div>

                {/* Salary by Domain */}
                <div className="bg-white border border-gray-200 rounded-xl p-5 space-y-4">
                  <h3 className="text-sm font-semibold text-gray-900">
                    Average Salary Range by Domain
                  </h3>
                  <div className="space-y-3">
                    {analyticsData.salary_by_category.map((row) => {
                      const maxSal = 220000
                      const minPct = Math.min(100, (row.Average_Min_Salary / maxSal) * 100)
                      const spanPct = Math.min(
                        100 - minPct,
                        ((row.Average_Max_Salary - row.Average_Min_Salary) / maxSal) * 100,
                      )
                      return (
                        <div key={row.category} className="space-y-1">
                          <div className="flex justify-between text-xs">
                            <span className="font-medium text-gray-800">{row.category}</span>
                            <span className="font-mono-num text-gray-600">
                              {formatMoney(row.Average_Min_Salary)}–
                              {formatMoney(row.Average_Max_Salary)}
                            </span>
                          </div>
                          <div className="h-2 bg-gray-100 rounded-full relative overflow-hidden">
                            <div
                              className="h-full bg-teal-600 rounded-full absolute"
                              style={{ left: `${minPct}%`, width: `${spanPct}%` }}
                            />
                          </div>
                        </div>
                      )
                    })}
                  </div>

                  {/* Workplace & Seniority Split */}
                  <div className="pt-3 border-t border-gray-100 grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-xs font-semibold text-gray-700 mb-2">
                        Workplace Split
                      </div>
                      <div className="space-y-1.5">
                        {analyticsData.job_type_distribution.map((w) => (
                          <div key={w['Job Type']} className="flex justify-between text-xs">
                            <span className="text-gray-600">{w['Job Type']}</span>
                            <span className="font-mono-num font-medium text-gray-900">
                              {w.Percentage}%
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                    <div>
                      <div className="text-xs font-semibold text-gray-700 mb-2">
                        Max Salary by Level
                      </div>
                      <div className="space-y-1.5">
                        {analyticsData.salary_by_experience.map((e) => (
                          <div key={e.experience_level} className="flex justify-between text-xs">
                            <span className="text-gray-600">{e.experience_level}</span>
                            <span className="font-mono-num font-medium text-gray-900">
                              {formatMoney(e.Average_Max_Salary)}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Job Explorer Table */}
            <div className="bg-white border border-gray-200 rounded-xl p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h3 className="text-sm font-semibold text-gray-900">Job Database Explorer</h3>
                  <p className="text-xs text-gray-500">
                    Showing {explorerJobs.length} of {allJobs.length} cleaned postings
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <div className="relative">
                    <Search className="w-3.5 h-3.5 text-gray-400 absolute left-2.5 top-2.5" />
                    <input
                      type="text"
                      value={explorerQuery}
                      onChange={(e) => setExplorerQuery(e.target.value)}
                      placeholder="Search role, company, skill..."
                      className="text-xs pl-8 pr-3 py-2 border border-gray-200 rounded-lg w-56"
                    />
                  </div>
                  <select
                    value={explorerLevel}
                    onChange={(e) => setExplorerLevel(e.target.value)}
                    className="text-xs border border-gray-200 rounded-lg px-2.5 py-2 bg-white text-gray-700"
                  >
                    <option value="All">All Levels</option>
                    {(boot?.filters?.experience_levels || []).map((lvl) => (
                      <option key={lvl} value={lvl}>
                        {lvl}
                      </option>
                    ))}
                  </select>
                  <select
                    value={explorerType}
                    onChange={(e) => setExplorerType(e.target.value)}
                    className="text-xs border border-gray-200 rounded-lg px-2.5 py-2 bg-white text-gray-700"
                  >
                    {(boot?.filters?.job_types || ['All']).map((t) => (
                      <option key={t} value={t}>
                        {t === 'All' ? 'All Types' : t}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="overflow-x-auto border border-gray-200 rounded-lg max-h-[420px]">
                <table className="w-full text-left text-xs">
                  <thead className="bg-gray-50 text-gray-500 font-semibold border-b border-gray-200 sticky top-0">
                    <tr>
                      <th className="px-3.5 py-2.5">Role</th>
                      <th className="px-3.5 py-2.5">Company</th>
                      <th className="px-3.5 py-2.5">Location</th>
                      <th className="px-3.5 py-2.5">Type</th>
                      <th className="px-3.5 py-2.5">Level</th>
                      <th className="px-3.5 py-2.5">Salary</th>
                      <th className="px-3.5 py-2.5">Skills</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100">
                    {explorerJobs.map((j) => (
                      <tr key={j.job_id} className="hover:bg-gray-50/70">
                        <td className="px-3.5 py-2.5 font-medium text-gray-900">{j.job_title}</td>
                        <td className="px-3.5 py-2.5 text-gray-600">{j.company}</td>
                        <td className="px-3.5 py-2.5 text-gray-600">{j.location}</td>
                        <td className="px-3.5 py-2.5 text-gray-600">{j.job_type}</td>
                        <td className="px-3.5 py-2.5 text-gray-600">{j.experience_level}</td>
                        <td className="px-3.5 py-2.5 font-mono-num text-gray-800 whitespace-nowrap">
                          {formatMoney(j.salary_min)}–{formatMoney(j.salary_max)}
                        </td>
                        <td className="px-3.5 py-2.5 text-gray-500 max-w-xs truncate">
                          {j.required_skills_clean}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}
      </main>
      )}

      {/* Trained Model Info Modal */}
      {showModelModal && (
        <div
          className="fixed inset-0 z-50 bg-black/30 backdrop-blur-[1px] flex items-center justify-center p-4"
          onClick={() => setShowModelModal(false)}
        >
          <div
            className="modal-surface bg-white border border-gray-200 rounded-xl max-w-md w-full p-5 space-y-4 shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Cpu className="w-4 h-4 text-teal-700" />
                <h3 className="text-sm font-semibold text-gray-900">Trained Model Artifact</h3>
              </div>
              <button
                onClick={() => setShowModelModal(false)}
                className="text-gray-400 hover:text-gray-700 cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="divide-y divide-gray-100 text-xs">
              <div className="py-2 flex justify-between">
                <span className="text-gray-500">Model File</span>
                <span className="font-mono-num text-gray-900">
                  {meta.model_file || 'models/job_recommender_model.pkl'}
                </span>
              </div>
              <div className="py-2 flex justify-between">
                <span className="text-gray-500">Architecture</span>
                <span className="text-gray-900 text-right max-w-[230px]">
                  {meta.model_type || 'TF-IDF + Hybrid Scorer'}
                </span>
              </div>
              <div className="py-2 flex justify-between">
                <span className="text-gray-500">Dataset</span>
                <span className="font-mono-num text-gray-900">
                  {meta.dataset_path || 'data/processed/clean_jobs.csv'}
                </span>
              </div>
              <div className="py-2 flex justify-between">
                <span className="text-gray-500">Vocabulary Size</span>
                <span className="font-mono-num text-gray-900">{meta.vocab_size || 2599}</span>
              </div>
              <div className="py-2 flex justify-between">
                <span className="text-gray-500">TF-IDF Matrix</span>
                <span className="font-mono-num text-gray-900">
                  {Array.isArray(meta.tfidf_matrix_shape)
                    ? `${meta.tfidf_matrix_shape[0]} × ${meta.tfidf_matrix_shape[1]}`
                    : '159 × 2599'}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
