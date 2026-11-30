import React from 'react'
import {
  ArrowRight,
  BarChart3,
  Bookmark,
  CheckCircle2,
  Compass,
  Cpu,
  FileSearch,
  Layers,
  Radar,
  Sparkles,
} from 'lucide-react'

export default function LandingPage({ summary = {}, meta = {}, onNavigate, onOpenModel }) {
  const navCards = [
    {
      id: 'match',
      title: 'Smart Role Matcher',
      desc: 'Upload a PDF/TXT resume or pick skills to rank openings with tunable hybrid weights.',
      cta: 'Open Matcher',
      icon: FileSearch,
      accent: 'bg-teal-50 text-teal-700 border-teal-200',
      hoverBorder: 'hover:border-teal-300',
    },
    {
      id: 'gap',
      title: 'Skill Gap & Radar',
      desc: 'Visualize your 5-axis technical coverage and get a prioritized learning roadmap.',
      cta: 'Analyze Gaps',
      icon: Radar,
      accent: 'bg-emerald-50 text-emerald-700 border-emerald-200',
      hoverBorder: 'hover:border-emerald-300',
    },
    {
      id: 'shortlist',
      title: 'Shortlist & Compare',
      desc: 'Bookmark promising roles and compare compensation, seniority, and skills side-by-side.',
      cta: 'View Shortlist',
      icon: Bookmark,
      accent: 'bg-sky-50 text-sky-700 border-sky-200',
      hoverBorder: 'hover:border-sky-300',
    },
    {
      id: 'market',
      title: 'Market & Explorer',
      desc: 'Inspect in-demand skills, salary bands by domain, and search all verified postings.',
      cta: 'Explore Market',
      icon: BarChart3,
      accent: 'bg-amber-50 text-amber-700 border-amber-200',
      hoverBorder: 'hover:border-amber-300',
    },
  ]

  const pipelineSteps = [
    {
      step: '01',
      title: 'Parse & Normalize',
      desc: 'Extracts experience and maps raw resume terms (e.g. K8s, Py) to 100+ canonical skills.',
    },
    {
      step: '02',
      title: 'TF-IDF + Hybrid Scoring',
      desc: 'Combines 1,2-gram cosine similarity with explicit skill overlap and experience-band fit.',
    },
    {
      step: '03',
      title: 'Explainable Ranking',
      desc: 'Surfaces exact matched skills, missing prerequisites, and actionable upskilling paths.',
    },
  ]

  return (
    <div className="relative overflow-hidden">
      {/* Subtle Ambient Background Orbs & Dot Grid */}
      <div className="pointer-events-none absolute inset-0 bg-dot-grid opacity-45 [mask-image:radial-gradient(ellipse_at_top,black_30%,transparent_75%)]" />
      <div className="pointer-events-none absolute -top-24 -left-24 w-96 h-96 rounded-full bg-teal-200/40 blur-3xl animate-pulse-orb" />
      <div
        className="pointer-events-none absolute top-16 right-0 w-96 h-96 rounded-full bg-emerald-200/35 blur-3xl animate-pulse-orb"
        style={{ animationDelay: '3s' }}
      />
      <div
        className="pointer-events-none absolute top-72 left-1/3 w-80 h-80 rounded-full bg-amber-100/45 blur-3xl animate-pulse-orb"
        style={{ animationDelay: '5s' }}
      />

      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 pt-10 pb-16 space-y-16">
        {/* HERO SECTION */}
        <section className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
          {/* Hero Left */}
          <div className="lg:col-span-7 space-y-6">
            <div className="animate-fade-up inline-flex items-center gap-2 bg-white/90 backdrop-blur border border-gray-200 rounded-full px-3.5 py-1.5 text-xs font-medium text-gray-700 shadow-xs">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              <span>AI Resume Screening &amp; Recommendation Engine</span>
              <span className="font-mono-num text-gray-400">
                · {meta.num_jobs || summary.total_jobs || 159} roles
              </span>
            </div>

            <h1 className="animate-fade-up animate-delay-100 text-4xl sm:text-5xl font-bold tracking-tight text-gray-950 leading-[1.12]">
              Match talent to roles with{' '}
              <span className="bg-gradient-to-r from-teal-700 via-emerald-600 to-teal-600 bg-clip-text text-transparent">
                explainable precision.
              </span>
            </h1>

            <p className="animate-fade-up animate-delay-200 text-base sm:text-lg text-gray-600 max-w-xl leading-relaxed">
              Screen resumes, quantify skill overlap against real market postings, and uncover
              high-ROI competencies — powered by our trained TF-IDF &amp; hybrid scoring model.
            </p>

            <div className="animate-fade-up animate-delay-300 flex flex-wrap items-center gap-3 pt-1">
              <button
                onClick={() => onNavigate('match')}
                className="group inline-flex items-center gap-2 bg-[#0F766E] hover:bg-[#0D655E] text-white text-sm font-semibold px-5 py-3 rounded-xl shadow-sm hover:shadow transition-all cursor-pointer"
              >
                <span>Start Matching</span>
                <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-0.5" />
              </button>

              <button
                onClick={() => onNavigate('gap')}
                className="inline-flex items-center gap-2 bg-white hover:bg-gray-50 text-gray-800 border border-gray-200 hover:border-gray-300 text-sm font-semibold px-5 py-3 rounded-xl transition-all cursor-pointer"
              >
                <Compass className="w-4 h-4 text-teal-700" />
                <span>Explore Skill Gap</span>
              </button>

              <button
                onClick={onOpenModel}
                className="inline-flex items-center gap-1.5 text-xs font-medium text-gray-500 hover:text-gray-900 px-3 py-2 cursor-pointer"
              >
                <Cpu className="w-3.5 h-3.5" />
                <span>Inspect Trained Model</span>
              </button>
            </div>

            {/* Key Metrics Strip */}
            <div className="animate-fade-up animate-delay-400 grid grid-cols-2 sm:grid-cols-4 gap-3 pt-4 max-w-xl">
              {[
                { label: 'Active Roles', value: summary.total_jobs || 159 },
                { label: 'Companies', value: summary.total_companies || 25 },
                { label: 'NLP Features', value: meta.vocab_size || 2599 },
                { label: 'Remote Share', value: `${summary.remote_pct || 35}%` },
              ].map((stat) => (
                <div
                  key={stat.label}
                  className="bg-white/80 backdrop-blur border border-gray-200/80 rounded-xl px-3.5 py-2.5"
                >
                  <div className="text-[11px] text-gray-500 font-medium">{stat.label}</div>
                  <div className="font-mono-num text-base font-bold text-gray-900 mt-0.5">
                    {stat.value}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Hero Right: Floating Live Match Preview */}
          <div className="lg:col-span-5 animate-fade-up animate-delay-200">
            <div className="animate-float-slow bg-white/95 backdrop-blur border border-gray-200 rounded-2xl p-6 shadow-xl shadow-gray-200/60 space-y-5">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-teal-700 mb-1">
                    <Sparkles className="w-3.5 h-3.5" />
                    Sample Match Output
                  </div>
                  <h3 className="text-base font-bold text-gray-900">
                    Senior ML Engineer
                  </h3>
                  <p className="text-xs text-gray-500">San Francisco · Hybrid · $160k–$210k</p>
                </div>
                <span className="font-mono-num text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-200 px-3 py-1 rounded-lg">
                  91.4% · Top Match
                </span>
              </div>

              {/* Animated Score Breakdown Bars */}
              <div className="space-y-2.5 bg-gray-50/90 border border-gray-100 rounded-xl p-3.5">
                {[
                  { label: 'Skill Overlap', pct: 92, color: 'bg-teal-600' },
                  { label: 'TF-IDF Semantic NLP', pct: 86, color: 'bg-emerald-500' },
                  { label: 'Experience Fit', pct: 100, color: 'bg-sky-600' },
                ].map((bar) => (
                  <div key={bar.label} className="space-y-1">
                    <div className="flex justify-between text-[11px]">
                      <span className="font-medium text-gray-600">{bar.label}</span>
                      <span className="font-mono-num font-semibold text-gray-900">{bar.pct}%</span>
                    </div>
                    <div className="h-1.5 bg-gray-200/70 rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full animate-bar-fill ${bar.color}`}
                        style={{ width: `${bar.pct}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              {/* Sample Matched Skills */}
              <div className="space-y-2">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-gray-400">
                  Detected &amp; Matched Skills
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {['Python', 'PyTorch', 'Docker', 'AWS', 'SQL'].map((skill) => (
                    <span
                      key={skill}
                      className="inline-flex items-center gap-1 text-xs font-medium bg-emerald-50 text-emerald-800 border border-emerald-200 px-2.5 py-0.5 rounded-md"
                    >
                      <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                      {skill}
                    </span>
                  ))}
                </div>
              </div>

              <button
                onClick={() => onNavigate('match')}
                className="w-full py-2.5 rounded-xl bg-gray-900 hover:bg-gray-800 text-white text-xs font-semibold flex items-center justify-center gap-2 transition-colors cursor-pointer"
              >
                <span>Try with your own resume</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </section>

        {/* NAVIGATION HUB: EXPLORE THE PLATFORM */}
        <section className="space-y-5 animate-fade-up animate-delay-300">
          <div className="flex flex-wrap items-end justify-between gap-2">
            <div>
              <h2 className="text-xl font-bold tracking-tight text-gray-900">
                Everything in one workspace
              </h2>
              <p className="text-sm text-gray-500 mt-0.5">
                Jump directly into any module of the screening and recommendation suite.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {navCards.map((card) => {
              const Icon = card.icon
              return (
                <button
                  key={card.id}
                  onClick={() => onNavigate(card.id)}
                  className={`group text-left bg-white border border-gray-200 ${card.hoverBorder} rounded-2xl p-5 transition-all duration-300 hover:-translate-y-1 hover:shadow-lg hover:shadow-gray-200/50 flex flex-col justify-between gap-5 cursor-pointer`}
                >
                  <div className="space-y-3.5">
                    <div
                      className={`w-10 h-10 rounded-xl border flex items-center justify-center ${card.accent}`}
                    >
                      <Icon className="w-5 h-5" />
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-gray-900">{card.title}</h3>
                      <p className="text-xs text-gray-500 mt-1.5 leading-relaxed">{card.desc}</p>
                    </div>
                  </div>

                  <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-teal-700">
                    <span>{card.cta}</span>
                    <ArrowRight className="w-3.5 h-3.5 transition-transform group-hover:translate-x-1" />
                  </div>
                </button>
              )
            })}
          </div>
        </section>

        {/* HOW THE MODEL WORKS */}
        <section className="bg-white border border-gray-200 rounded-2xl p-6 sm:p-8 space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-teal-50 border border-teal-200 text-teal-700 flex items-center justify-center">
                <Layers className="w-4 h-4" />
              </div>
              <div>
                <h2 className="text-base font-bold text-gray-900">How the Hybrid Engine Works</h2>
                <p className="text-xs text-gray-500">
                  Backed by {meta.model_file || 'models/job_recommender_model.pkl'}
                </p>
              </div>
            </div>

            <button
              onClick={onOpenModel}
              className="text-xs font-semibold text-teal-700 hover:text-teal-800 border border-teal-200 bg-teal-50/60 hover:bg-teal-50 px-3.5 py-1.5 rounded-lg transition-colors cursor-pointer"
            >
              View Model Specs
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {pipelineSteps.map((s) => (
              <div
                key={s.step}
                className="bg-gray-50/70 border border-gray-100 rounded-xl p-4 space-y-2"
              >
                <span className="font-mono-num text-xs font-bold text-teal-700">{s.step}</span>
                <h3 className="text-sm font-semibold text-gray-900">{s.title}</h3>
                <p className="text-xs text-gray-600 leading-relaxed">{s.desc}</p>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  )
}
