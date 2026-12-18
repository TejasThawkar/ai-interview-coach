// Roadmap preparation and saved roadmap management page
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  BookOpen,
  BriefcaseBusiness,
  Clock,
  CalendarDays,
  Loader2,
  Sparkles,
  AlertCircle,
  ChevronDown,
  CheckCircle2,
  Circle,
  PlayCircle,
  Copy,
  Check,
  GraduationCap,
} from 'lucide-react'

import { getDomains } from '../services/topicService'
import {
  generateRoadmap,
  updateWeekStatus,
  getRoadmap,
  getAllRoadmaps,
  type RoadmapListItem,
  type RoadmapResponse,
  type GenerateRoadmapRequest,
  type WeekStatus,
} from '../services/roadmapService'

const SELECTED_ROADMAP_STORAGE_KEY = 'ai-coach-selected-roadmap-id'
export default function LearningRoadmapPage() {
  const navigate = useNavigate()

  const [domains, setDomains] = useState<string[]>([])
  const [domain, setDomain] = useState('')
  const [experience, setExperience] = useState('Fresher')
  const [duration, setDuration] = useState(4)
  const [weeklyHours, setWeeklyHours] = useState(10)
  const [targetRole, setTargetRole] = useState('Java Backend Developer')
  const [expandedWeek, setExpandedWeek] = useState<number | null>(1)
  const [updatingWeek, setUpdatingWeek] = useState<number | null>(null)
  const [allRoadmaps, setAllRoadmaps] = useState<RoadmapListItem[]>([])
  const [loadingVersionId, setLoadingVersionId] = useState<string | null>(null)
  const [copiedId, setCopiedId] = useState(false)

  const [roadmap, setRoadmap] = useState<RoadmapResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState('')

  const persistSelectedRoadmap = (roadmapId: string) => {
    localStorage.setItem(SELECTED_ROADMAP_STORAGE_KEY, roadmapId)
  }

  const syncFormWithRoadmap = (loaded: RoadmapResponse) => {
    setDomain(loaded.domain)
    setTargetRole(loaded.target_role)
    setExperience(loaded.experience)
    setDuration(loaded.duration_weeks)
    setWeeklyHours(loaded.weekly_hours)
  }

  useEffect(() => {
    let cancelled = false

    const initializePage = async () => {
      try {
        setLoading(true)
        setError('')

        const [domainList, savedRoadmaps] = await Promise.all([
          getDomains(),
          getAllRoadmaps(),
        ])

        if (cancelled) return

        setDomains(domainList)
        setAllRoadmaps(savedRoadmaps)

        if (savedRoadmaps.length === 0) {
          setRoadmap(null)
          localStorage.removeItem(SELECTED_ROADMAP_STORAGE_KEY)
          setDomain(domainList[0] ?? '')
          return
        }

        // The API returns all saved roadmaps newest first.
        // Always open the newest roadmap when entering this page.
        const newestRoadmap = await getRoadmap(savedRoadmaps[0].roadmap_id)

        if (cancelled) return

        setRoadmap(newestRoadmap)
        setExpandedWeek(newestRoadmap.weeks[0]?.week_number ?? null)
        syncFormWithRoadmap(newestRoadmap)
        persistSelectedRoadmap(newestRoadmap.roadmap_id)
      } catch (err) {
        console.error('Failed to initialize roadmaps:', err)
        if (!cancelled) {
          setError('Unable to load saved roadmaps. Please try again.')
        }
      } finally {
        if (!cancelled) setLoading(false)
      }
    }

    void initializePage()
    return () => { cancelled = true }
  }, [])

  const handleDomainChange = (newDomain: string) => {
    setDomain(newDomain)
  }

  const handleCopyRoadmapId = async () => {
    if (!roadmap) return

    try {
      await navigator.clipboard.writeText(roadmap.roadmap_id)
      setCopiedId(true)
      window.setTimeout(() => setCopiedId(false), 2000)
    } catch (err) {
      console.error('Failed to copy roadmap ID:', err)
      setError('Unable to copy Roadmap ID to clipboard.')
    }
  }

  const handleGenerateRoadmap = async () => {
    if (!domain || !targetRole.trim()) {
      setError('Please select a domain and enter a target job role.')
      return
    }

    const payload: GenerateRoadmapRequest = {
      domain,
      target_role: targetRole.trim(),
      experience,
      duration_weeks: duration,
      weekly_hours: weeklyHours,
    }

    try {
      setGenerating(true)
      setError('')

      const result = await generateRoadmap(payload)
      setRoadmap(result)
      setExpandedWeek(result.weeks[0]?.week_number ?? null)

      setDomain(result.domain)
      setTargetRole(result.target_role)
      setExperience(result.experience)
      setDuration(result.duration_weeks)
      setWeeklyHours(result.weekly_hours)

      persistSelectedRoadmap(result.roadmap_id)

      const updatedRoadmaps = await getAllRoadmaps()
      setAllRoadmaps(updatedRoadmaps)
    } catch (err) {
      console.error('Roadmap generation failed:', err)
      setError('Unable to generate roadmap. Please try again.')
    } finally {
      setGenerating(false)
    }
  }

  const handleUpdateWeekStatus = async (
    weekNumber: number,
    status: WeekStatus
  ) => {
    if (!roadmap) return

    try {
      setUpdatingWeek(weekNumber)
      setError('')

      const result = await updateWeekStatus(
        roadmap.roadmap_id,
        weekNumber,
        status
      )

      setRoadmap((previous) => {
        if (!previous) return previous

        return {
          ...previous,
          weeks: previous.weeks.map((week) =>
            week.week_number === weekNumber
              ? { ...week, status: result.status }
              : week
          ),
        }
      })
    } catch (err) {
      console.error('Failed to update week status:', err)
      setError(`Unable to update progress for Week ${weekNumber}.`)
    } finally {
      setUpdatingWeek(null)
    }
  }

  const handleLoadVersion = async (roadmapId: string) => {
    try {
      setLoadingVersionId(roadmapId)
      setError('')

      const result = await getRoadmap(roadmapId)

      setRoadmap(result)
      setExpandedWeek(result.weeks[0]?.week_number ?? null)
      syncFormWithRoadmap(result)
      persistSelectedRoadmap(result.roadmap_id)

      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (err) {
      console.error('Failed to load roadmap version:', err)
      setError('Unable to load the selected roadmap version.')
    } finally {
      setLoadingVersionId(null)
    }
  }

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center text-slate-400">
        <Loader2 className="mr-2 animate-spin" />
        Loading roadmap configuration...
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-6xl space-y-8 p-6 lg:p-8">
      <div>
        <p className="text-sm font-medium text-violet-400">
          PERSONALIZED LEARNING
        </p>

        <h1 className="mt-2 text-3xl font-bold text-slate-100 dark:text-white">
          Preparation Roadmap
        </h1>

        <p className="mt-2 text-slate-400">
          Build a structured learning plan based on your career goals.
        </p>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      <motion.section
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="space-y-6 rounded-2xl border border-slate-700/60 bg-slate-900/70 p-6"
      >
        <div className="flex items-center gap-3">
          <BriefcaseBusiness className="text-violet-400" />
          <h2 className="text-lg font-semibold text-white">
            Roadmap Configuration
          </h2>
        </div>

        <div className="grid gap-5 md:grid-cols-2">
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Developer Domain
            </label>

            <select
              value={domain}
              onChange={(event) => handleDomainChange(event.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none focus:border-violet-500"
            >
              {domains.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Experience Level
            </label>

            <select
              value={experience}
              onChange={(event) => setExperience(event.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none focus:border-violet-500"
            >
              <option value="Fresher">Fresher</option>
              <option value="Less than 1 year">Less than 1 year</option>
              <option value="1 year">1 year</option>
              <option value="2 years">2 years</option>
              <option value="3 years">3 years</option>
              <option value="4 years">4 years</option>
              <option value="5+ years">5+ years</option>
            </select>
          </div>

          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Preparation Duration
            </label>

            <div className="relative">
              <CalendarDays
                size={17}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-violet-400"
              />

              <select
                value={duration}
                onChange={(event) => setDuration(Number(event.target.value))}
                className="w-full rounded-xl border border-slate-700 bg-slate-950 py-3 pl-10 pr-4 text-white outline-none focus:border-violet-500"
              >
                {Array.from({ length: 52 }, (_, index) => index + 1).map(
                  (week) => (
                    <option key={week} value={week}>
                      {week} {week === 1 ? 'Week' : 'Weeks'}
                    </option>
                  )
                )}
              </select>
            </div>
          </div>

          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Available Study Hours / Week
            </label>

            <div className="relative">
              <Clock
                size={17}
                className="absolute left-3 top-1/2 -translate-y-1/2 text-violet-400"
              />

              <select
                value={weeklyHours}
                onChange={(event) =>
                  setWeeklyHours(Number(event.target.value))
                }
                className="w-full rounded-xl border border-slate-700 bg-slate-950 py-3 pl-10 pr-4 text-white outline-none focus:border-violet-500"
              >
                {Array.from({ length: 80 }, (_, index) => index + 1).map(
                  (hours) => (
                    <option key={hours} value={hours}>
                      {hours} Hours
                    </option>
                  )
                )}
              </select>
            </div>
          </div>

          <div className="md:col-span-2">
            <label className="mb-2 block text-sm text-slate-300">
              Target Job Role
            </label>

            <input
              value={targetRole}
              onChange={(event) => setTargetRole(event.target.value)}
              placeholder="e.g. Java Backend Developer"
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none focus:border-violet-500"
            />
          </div>
        </div>

        <button
          onClick={handleGenerateRoadmap}
          disabled={generating || !domain}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3 font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {generating ? (
            <>
              <Loader2 className="animate-spin" size={18} />
              Generating Roadmap...
            </>
          ) : (
            <>
              <Sparkles size={18} />
              Generate Preparation Roadmap
            </>
          )}
        </button>
      </motion.section>

      {roadmap && (
        <section className="space-y-6">
          {/* Roadmap Overview */}
          <div className="rounded-2xl border border-slate-700/60 bg-slate-900/70 p-6">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-center gap-3">
                <BookOpen className="text-violet-400" />
                <h2 className="text-xl font-semibold text-white">
                  Your Preparation Plan
                </h2>
              </div>

              <button
                onClick={() => {
                  persistSelectedRoadmap(roadmap.roadmap_id)
                  navigate('/learning', {
                    state: { roadmapId: roadmap.roadmap_id },
                  })
                }}
                className="flex items-center gap-2 rounded-xl bg-violet-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-violet-500"
              >
                <GraduationCap size={17} />
                Open in Guided Learning
              </button>
            </div>

            <div className="mt-5 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-700 bg-slate-950/70 px-4 py-3">
              <div className="min-w-0">
                <p className="text-xs text-slate-400">Roadmap ID</p>
                <p className="mt-1 break-all font-mono text-sm text-violet-300">
                  {roadmap.roadmap_id}
                </p>
              </div>

              <button
                onClick={() => void handleCopyRoadmapId()}
                className="flex shrink-0 items-center gap-2 rounded-lg border border-slate-600 px-3 py-2 text-xs font-medium text-slate-200 transition hover:bg-slate-800"
              >
                {copiedId ? (
                  <>
                    <Check size={15} className="text-emerald-400" />
                    Copied!
                  </>
                ) : (
                  <>
                    <Copy size={15} />
                    Copy ID
                  </>
                )}
              </button>
            </div>

            <div className="mt-6 grid grid-cols-2 gap-5 md:grid-cols-4">
              <div>
                <p className="text-sm text-slate-400">Duration</p>
                <p className="mt-1 text-xl font-bold text-white">
                  {roadmap.duration_weeks} weeks
                </p>
              </div>

              <div>
                <p className="text-sm text-slate-400">Weekly Hours</p>
                <p className="mt-1 text-xl font-bold text-white">
                  {roadmap.weekly_hours}
                </p>
              </div>

              <div>
                <p className="text-sm text-slate-400">Version</p>
                <p className="mt-1 text-xl font-bold text-white">
                  {roadmap.version}
                </p>
              </div>

              <div>
                <p className="text-sm text-slate-400">Total Weeks</p>
                <p className="mt-1 text-xl font-bold text-white">
                  {roadmap.weeks.length}
                </p>
              </div>
            </div>

            <div className="mt-5 space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-slate-400">Overall Progress</span>
                <span className="text-violet-400">
                  {Math.round(
                    (roadmap.weeks.filter(
                      (week) => week.status === 'completed'
                    ).length /
                      Math.max(roadmap.weeks.length, 1)) *
                      100
                  )}
                  %
                </span>
              </div>

              <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                <div
                  className="h-full rounded-full bg-violet-500 transition-all"
                  style={{
                    width: `${
                      (roadmap.weeks.filter(
                        (week) => week.status === 'completed'
                      ).length /
                        Math.max(roadmap.weeks.length, 1)) *
                      100
                    }%`,
                  }}
                />
              </div>
            </div>

            <p className="mt-5 text-sm text-slate-300">
              <strong>Target Role:</strong> {roadmap.target_role}
            </p>

            <p className="mt-1 text-sm text-slate-300">
              <strong>Domain:</strong> {roadmap.domain}
            </p>

            <p className="mt-1 text-sm text-slate-300">
              <strong>Experience:</strong> {roadmap.experience}
            </p>
          </div>

          {/* Weekly Learning Plans */}
          <div className="space-y-4">
            {roadmap.weeks.map((week) => {
              const isExpanded = expandedWeek === week.week_number

              return (
                <motion.div
                  key={week.week_id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="overflow-hidden rounded-xl border border-slate-700/60 bg-slate-900/70"
                >
                  <button
                    onClick={() =>
                      setExpandedWeek(
                        isExpanded ? null : week.week_number
                      )
                    }
                    className="flex w-full items-center justify-between gap-4 p-5 text-left hover:bg-slate-800/50"
                  >
                    <div className="flex items-center gap-3">
                      {week.status === 'completed' ? (
                        <CheckCircle2 className="text-emerald-400" />
                      ) : week.status === 'in_progress' ? (
                        <PlayCircle className="text-amber-400" />
                      ) : (
                        <Circle className="text-slate-500" />
                      )}

                      <div>
                        <h3 className="font-semibold text-white">
                          Week {week.week_number}: {week.title}
                        </h3>

                        <p className="mt-1 text-xs capitalize text-slate-400">
                          {week.status.replace('_', ' ')}
                        </p>
                      </div>
                    </div>

                    <ChevronDown
                      className={`text-slate-400 transition-transform ${
                        isExpanded ? 'rotate-180' : ''
                      }`}
                    />
                  </button>

                  {isExpanded && (
                    <div className="space-y-6 border-t border-slate-700 p-5">
                      {/* Weekly Goal */}
                      <div>
                        <h4 className="font-semibold text-violet-300">
                          Weekly Goal
                        </h4>
                        <p className="mt-2 text-sm text-slate-300">
                          {week.goal}
                        </p>
                      </div>

                      {/* Topics */}
                      <div>
                        <h4 className="font-semibold text-white">
                          Topics to Cover
                        </h4>

                        <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-300">
                          {week.topics.map((topic, index) => (
                            <li key={index}>{topic}</li>
                          ))}
                        </ul>
                      </div>

                      {/* Learning Activities */}
                      <div>
                        <h4 className="font-semibold text-white">
                          Learning Activities
                        </h4>

                        <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-300">
                          {week.learning_activities.map((activity, index) => (
                            <li key={index}>{activity}</li>
                          ))}
                        </ul>
                      </div>

                      {/* Practice Tasks */}
                      <div>
                        <h4 className="font-semibold text-white">
                          Practice Tasks
                        </h4>

                        <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-300">
                          {week.practice_tasks.map((task, index) => (
                            <li key={index}>{task}</li>
                          ))}
                        </ul>
                      </div>

                      {/* Weekly Checkpoint */}
                      <div>
                        <h4 className="font-semibold text-white">
                          Weekly Checkpoint
                        </h4>

                        <div className="mt-3 rounded-lg bg-blue-500/10 p-4 text-sm text-blue-300">
                          {week.checkpoint}
                        </div>
                      </div>

                      {/* Progress Update */}
                      <div className="border-t border-slate-700 pt-5">
                        <label className="mb-2 block text-sm font-medium text-slate-300">
                          Update Progress
                        </label>

                        <select
                          value={week.status}
                          disabled={updatingWeek === week.week_number}
                          onChange={(event) =>
                            void handleUpdateWeekStatus(
                              week.week_number,
                              event.target.value as WeekStatus
                            )
                          }
                          className="w-full rounded-lg border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none focus:border-violet-500 disabled:opacity-50"
                        >
                          <option value="not_started">Not Started</option>
                          <option value="in_progress">In Progress</option>
                          <option value="completed">Completed</option>
                        </select>

                        {updatingWeek === week.week_number && (
                          <p className="mt-2 text-xs text-violet-400">
                            Updating progress...
                          </p>
                        )}
                      </div>
                    </div>
                  )}
                </motion.div>
              )
            })}
          </div>
        </section>
      )}

      {/* Previous Roadmap Versions - always visible */}
      {/* All Saved Roadmaps */}
      <section className="rounded-2xl border border-slate-700/60 bg-slate-900/70 p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-semibold text-white">
              All Saved Roadmaps
            </h2>
            <p className="mt-1 text-sm text-slate-400">
              Your previously generated preparation plans.
            </p>
          </div>

          <span className="rounded-lg bg-violet-500/10 px-3 py-2 text-sm text-violet-300">
            {allRoadmaps.length} Saved Roadmaps
          </span>
        </div>

        {allRoadmaps.length > 0 ? (
          <div className="mt-5 space-y-3">
            {allRoadmaps.map((item) => {
              const isCurrent = roadmap?.roadmap_id === item.roadmap_id

              return (
                <div
                  key={item.roadmap_id}
                  className={`flex flex-wrap items-center justify-between gap-4 rounded-xl border p-4 ${
                    isCurrent
                      ? 'border-violet-500/60 bg-violet-500/10'
                      : 'border-slate-700 bg-slate-950/30'
                  }`}
                >
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <p className="font-semibold text-white">
                        {item.target_role}
                      </p>

                      <span className="rounded-md bg-slate-800 px-2 py-1 text-xs text-slate-300">
                        Version {item.version}
                      </span>

                      {isCurrent && (
                        <span className="rounded-md bg-violet-500/20 px-2 py-1 text-xs text-violet-300">
                          Active
                        </span>
                      )}
                    </div>

                    <p className="mt-2 break-all font-mono text-xs text-slate-400">
                      ID: {item.roadmap_id}
                    </p>

                    <div className="mt-2 flex flex-wrap gap-3 text-xs text-slate-400">
                      <span>Domain: {item.domain}</span>
                      <span>Experience: {item.experience}</span>
                      <span>Duration: {item.duration_weeks} weeks</span>
                      <span>Study: {item.weekly_hours} hrs/week</span>
                    </div>

                    <p className="mt-2 text-xs text-slate-500">
                      Created: {new Date(item.created_at).toLocaleString()}
                    </p>
                  </div>

                  <button
                    onClick={() => void handleLoadVersion(item.roadmap_id)}
                    disabled={loadingVersionId !== null}
                    className="shrink-0 rounded-lg border border-violet-500 px-4 py-2 text-sm font-medium text-violet-300 transition hover:bg-violet-500/10 disabled:opacity-50"
                  >
                    {loadingVersionId === item.roadmap_id
                      ? 'Loading...'
                      : isCurrent
                        ? 'Reload'
                        : 'Load Roadmap'}
                  </button>
                </div>
              )
            })}
          </div>
        ) : (
          <p className="mt-5 text-sm text-slate-400">
            No saved roadmaps found. Generate your first preparation roadmap.
          </p>
        )}
      </section>
    </div>
  )
}
