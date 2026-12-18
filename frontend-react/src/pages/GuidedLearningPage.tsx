import { useCallback, useEffect, useMemo, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  CircleHelp,
  Clock3,
  GraduationCap,
  Loader2,
  MessageSquareText,
  PlayCircle,
  RefreshCw,
  Sparkles,
  Target,
} from 'lucide-react'

import { getDomains } from '../services/topicService'
import { getRoadmap, getRoadmapVersions, type RoadmapResponse } from '../services/roadmapService'
import {
  completeLearningSession,
  generateLearningLessons,
  getLearningProgress,
  getLearningSession,
  startLearningSession,
  submitLearningAnswer,
  updateLearningLessonStatus,
  type LearningAttempt,
  type LearningLesson,
  type LearningProgress,
  type LearningSessionDetail,
} from '../services/learningService'

const inputClass =
  'w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none transition focus:border-violet-500'

const cardClass =
  'rounded-2xl border border-slate-700/60 bg-slate-900/70 p-6'

const SELECTED_ROADMAP_STORAGE_KEY = 'ai-coach-selected-roadmap-id'

const slugify = (value: string) =>
  value.toLocaleLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')

const formatStatus = (value: string) =>
  value.replaceAll('_', ' ').replace(/\b\w/g, (letter) => letter.toUpperCase())

export default function GuidedLearningPage() {
  const location = useLocation()
  const [roadmapId, setRoadmapId] = useState('')
  const [roadmap, setRoadmap] = useState<RoadmapResponse | null>(null)
  const [selectedWeekId, setSelectedWeekId] = useState('')
  const [selectedTopic, setSelectedTopic] = useState('')
  const [session, setSession] = useState<LearningSessionDetail | null>(null)
  const [selectedLessonIndex, setSelectedLessonIndex] = useState(0)
  const [topicProgress, setTopicProgress] = useState<LearningProgress | null>(null)
  const [answers, setAnswers] = useState<Record<string, string>>({})
  const [expandedHints, setExpandedHints] = useState<Record<number, boolean>>({})
  const [expandedAttempts, setExpandedAttempts] = useState<Record<number, boolean>>({})
  const [loadingRoadmap, setLoadingRoadmap] = useState(false)
  const [startingSession, setStartingSession] = useState(false)
  const [generatingLessons, setGeneratingLessons] = useState(false)
  const [submittingQuestion, setSubmittingQuestion] = useState<number | null>(null)
  const [updatingLesson, setUpdatingLesson] = useState(false)
  const [completingSession, setCompletingSession] = useState(false)
  const [loadingProgress, setLoadingProgress] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const selectedWeek = useMemo(
    () => roadmap?.weeks.find((week) => week.week_id === selectedWeekId) ?? null,
    [roadmap, selectedWeekId]
  )

  const lessons = session?.lessons ?? []
  const selectedLesson: LearningLesson | null =
    lessons[selectedLessonIndex] ?? null
  const completedLessons = lessons.filter(
    (lesson) => lesson.status === 'completed'
  ).length
  const totalLessons = lessons.length
  const progressPercent =
    totalLessons > 0 ? Math.round((completedLessons / totalLessons) * 100) : 0

  const refreshSession = async (sessionId: string) => {
    const refreshed = await getLearningSession(sessionId)
    setSession(refreshed)
    setSelectedLessonIndex((current) =>
      Math.min(current, Math.max(refreshed.lessons.length - 1, 0))
    )
    return refreshed
  }

  const loadRoadmapById = useCallback(async (
    targetId: string,
    { showSuccessNotice = true }: { showSuccessNotice?: boolean } = {}
  ) => {
    const trimmedId = targetId.trim()
    if (!trimmedId) {
      setError('Please enter a preparation roadmap ID.')
      return false
    }

    try {
      setLoadingRoadmap(true)
      setError('')
      if (showSuccessNotice) {
        setNotice('')
      }
      const result = await getRoadmap(trimmedId)
      setRoadmap(result)
      setRoadmapId(result.roadmap_id)
      localStorage.setItem(SELECTED_ROADMAP_STORAGE_KEY, result.roadmap_id)
      setSelectedWeekId(result.weeks[0]?.week_id ?? '')
      setSelectedTopic(result.weeks[0]?.topics[0] ?? '')
      setSession(null)
      setTopicProgress(null)
      setSelectedLessonIndex(0)
      setAnswers({})
      if (showSuccessNotice) {
        setNotice('Roadmap loaded successfully.')
      }
      return true
    } catch (err) {
      console.error('Failed to load roadmap:', err)
      return false
    } finally {
      setLoadingRoadmap(false)
    }
  }, [])

  const handleLoadRoadmap = async () => {
    if (!roadmapId.trim()) {
      setError('Please enter a preparation roadmap ID.')
      return
    }

    const loaded = await loadRoadmapById(roadmapId, { showSuccessNotice: true })
    if (!loaded) {
      setError('Unable to load this roadmap. Check the ID and try again.')
    }
  }

  useEffect(() => {
    const autoLoadSelectedRoadmap = async () => {
      const stateRoadmapId = (
        location.state as { roadmapId?: string } | null
      )?.roadmapId
      const savedRoadmapId = localStorage.getItem(SELECTED_ROADMAP_STORAGE_KEY)
      const preferredId = stateRoadmapId || savedRoadmapId

      if (preferredId) {
        setRoadmapId(preferredId)
        const loaded = await loadRoadmapById(preferredId, {
          showSuccessNotice: false,
        })
        if (loaded) {
          return
        }
        if (savedRoadmapId === preferredId) {
          localStorage.removeItem(SELECTED_ROADMAP_STORAGE_KEY)
        }
      }

      try {
        const domains = await getDomains()
        const defaultDomain = domains[0]
        if (!defaultDomain) return

        const versions = await getRoadmapVersions(
          defaultDomain,
          'Java Backend Developer'
        )
        if (versions.length > 0) {
          await loadRoadmapById(versions[0].roadmap_id, {
            showSuccessNotice: false,
          })
        }
      } catch (err) {
        console.error('Auto-loading latest roadmap failed:', err)
      }
    }

    void autoLoadSelectedRoadmap()
  }, [location.state, loadRoadmapById])

  const handleWeekChange = (weekId: string) => {
    const week = roadmap?.weeks.find((item) => item.week_id === weekId)
    setSelectedWeekId(weekId)
    setSelectedTopic(week?.topics[0] ?? '')
    setSession(null)
    setTopicProgress(null)
    setSelectedLessonIndex(0)
    setAnswers({})
    setNotice('')
  }

  const handleStartSession = async () => {
    if (!roadmap || !selectedWeek || !selectedTopic) {
      setError('Select a preparation week and topic first.')
      return
    }

    try {
      setStartingSession(true)
      setError('')
      setNotice('')
      const topicId = slugify(selectedTopic)
      const created = await startLearningSession({
        roadmap_id: roadmap.roadmap_id,
        week_id: selectedWeek.week_id,
        topic_id: topicId,
        topic_name: selectedTopic,
      })
      const details = await getLearningSession(created.session_id)
      setSession(details)
      setSelectedLessonIndex(0)
      setAnswers({})
      setTopicProgress(null)
      setNotice(
        details.lessons.length > 0
          ? 'Your existing learning progress has been restored.'
          : 'Learning session created successfully.'
      )
    } catch (err) {
      console.error('Failed to start learning session:', err)
      setError('Unable to start or resume this learning session.')
    } finally {
      setStartingSession(false)
    }
  }

  const handleGenerateLessons = async () => {
    if (!session) return

    try {
      setGeneratingLessons(true)
      setError('')
      setNotice('AI Tutor is preparing your lessons. This may take a few minutes...')
      await generateLearningLessons(session.session_id)
      const refreshed = await refreshSession(session.session_id)
      setSelectedLessonIndex(0)
      setNotice(`Successfully generated ${refreshed.lessons.length} lessons.`)
    } catch (err) {
      console.error('Failed to generate learning lessons:', err)
      setError('Unable to generate lessons. Please try again.')
      setNotice('')
    } finally {
      setGeneratingLessons(false)
    }
  }

  const handleMarkLessonComplete = async () => {
    if (!session || !selectedLesson) return

    try {
      setUpdatingLesson(true)
      setError('')
      await updateLearningLessonStatus(selectedLesson.lesson_id, 'completed')
      await refreshSession(session.session_id)
      setNotice('Lesson marked as completed.')
    } catch (err) {
      console.error('Failed to update lesson status:', err)
      setError('Unable to update lesson progress.')
    } finally {
      setUpdatingLesson(false)
    }
  }

  const handleSubmitAnswer = async (questionIndex: number) => {
    if (!session || !selectedLesson) return
    const answerKey = `${selectedLesson.lesson_id}-${questionIndex}`
    const learnerAnswer = (answers[answerKey] ?? '').trim()

    if (!learnerAnswer) {
      setError('Please enter your answer before submitting it.')
      return
    }

    try {
      setSubmittingQuestion(questionIndex)
      setError('')
      setNotice('AI Tutor is evaluating your answer. This may take a few minutes...')
      await submitLearningAnswer(session.session_id, selectedLesson.lesson_id, {
        question_index: questionIndex,
        learner_answer: learnerAnswer,
      })
      await refreshSession(session.session_id)
      setNotice('Assessment completed. Your feedback has been saved.')
    } catch (err) {
      console.error('Failed to submit learning answer:', err)
      setError('Unable to evaluate your answer. Please try again.')
      setNotice('')
    } finally {
      setSubmittingQuestion(null)
    }
  }

  const handleLoadProgress = async () => {
    if (!session) return

    try {
      setLoadingProgress(true)
      setError('')
      const result = await getLearningProgress(
        session.roadmap_id,
        session.week_id,
        session.topic_id
      )
      setTopicProgress(result)
    } catch (err) {
      console.error('Failed to load topic progress:', err)
      setError('Unable to retrieve topic progress for this session.')
    } finally {
      setLoadingProgress(false)
    }
  }

  const handleCompleteSession = async () => {
    if (!session) return

    try {
      setCompletingSession(true)
      setError('')
      await completeLearningSession(session.session_id)
      const refreshed = await refreshSession(session.session_id)
      setNotice(
        refreshed.status === 'completed'
          ? 'Learning session completed successfully.'
          : 'Session updated.'
      )
    } catch (err) {
      console.error('Failed to complete learning session:', err)
      setError('Unable to complete the session. Make sure every lesson is completed.')
    } finally {
      setCompletingSession(false)
    }
  }

  const getQuestionAttempts = (
    lesson: LearningLesson,
    question: string
  ): LearningAttempt[] =>
    [...(lesson.attempts ?? [])]
      .filter((attempt) => attempt.question === question)
      .sort((a, b) => a.created_at.localeCompare(b.created_at))

  return (
    <div className="mx-auto max-w-6xl space-y-8 p-6 lg:p-8">
      <div>
        <p className="text-sm font-medium text-violet-400">PERSONALIZED LEARNING</p>
        <h1 className="mt-2 text-3xl font-bold text-slate-100 dark:text-white">
          AI Guided Learning
        </h1>
        <p className="mt-2 text-slate-400">
          Learn technical concepts step by step with AI-generated lessons,
          practice questions, and personalized feedback.
        </p>
      </div>

      {error && (
        <div className="flex items-start gap-2 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          <AlertCircle size={18} className="mt-0.5 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {notice && (
        <div className="flex items-start gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm text-emerald-300">
          <CheckCircle2 size={18} className="mt-0.5 shrink-0" />
          <span>{notice}</span>
        </div>
      )}

      <motion.section
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className={cardClass}
      >
        <div className="mb-5 flex items-center gap-3">
          <BookOpen className="text-violet-400" />
          <div>
            <h2 className="text-lg font-semibold text-white">
              1. Select Your Preparation Roadmap
            </h2>
            <p className="text-sm text-slate-400">
              Enter the ID of a roadmap generated in Preparation Roadmap.
            </p>
          </div>
        </div>

        <div className="flex flex-col gap-3 sm:flex-row">
          <input
            value={roadmapId}
            onChange={(event) => setRoadmapId(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter') void handleLoadRoadmap()
            }}
            placeholder="Enter or paste a preparation roadmap ID..."
            className={inputClass}
          />
          <button
            onClick={() => void handleLoadRoadmap()}
            disabled={loadingRoadmap}
            className="flex shrink-0 items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3 font-semibold text-white transition hover:bg-violet-500 disabled:opacity-50"
          >
            {loadingRoadmap ? (
              <Loader2 size={18} className="animate-spin" />
            ) : (
              <RefreshCw size={18} />
            )}
            Load Roadmap
          </button>
        </div>
      </motion.section>

      {roadmap && (
        <>
          <section className={cardClass}>
            <div className="mb-5 flex items-center gap-3">
              <GraduationCap className="text-violet-400" />
              <h2 className="text-lg font-semibold text-white">Selected Roadmap</h2>
            </div>
            <div className="grid gap-4 sm:grid-cols-3">
              <div className="rounded-xl bg-slate-950/70 p-4">
                <p className="text-xs text-slate-400">Target Role</p>
                <p className="mt-1 font-semibold text-white">{roadmap.target_role}</p>
              </div>
              <div className="rounded-xl bg-slate-950/70 p-4">
                <p className="text-xs text-slate-400">Duration</p>
                <p className="mt-1 font-semibold text-white">
                  {roadmap.duration_weeks} weeks
                </p>
              </div>
              <div className="rounded-xl bg-slate-950/70 p-4">
                <p className="text-xs text-slate-400">Version</p>
                <p className="mt-1 font-semibold text-white">{roadmap.version}</p>
              </div>
            </div>
            <div className="mt-4 flex flex-wrap gap-x-6 gap-y-2 text-sm text-slate-300">
              <span><strong>Domain:</strong> {roadmap.domain}</span>
              <span><strong>Experience:</strong> {roadmap.experience}</span>
              <span>
                <strong>Roadmap ID:</strong>{' '}
                <code className="font-mono text-xs text-violet-300">{roadmap.roadmap_id}</code>
              </span>
            </div>
          </section>

          <section className={cardClass}>
            <div className="mb-5 flex items-center gap-3">
              <Target className="text-violet-400" />
              <h2 className="text-lg font-semibold text-white">
                2. Choose Your Learning Topic
              </h2>
            </div>

            <div className="grid gap-5 md:grid-cols-2">
              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Select Preparation Week
                </label>
                <select
                  value={selectedWeekId}
                  onChange={(event) => handleWeekChange(event.target.value)}
                  className={inputClass}
                >
                  {roadmap.weeks.map((week) => (
                    <option key={week.week_id} value={week.week_id}>
                      Week {week.week_number}: {week.title}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="mb-2 block text-sm text-slate-300">
                  Select Topic to Learn
                </label>
                <select
                  value={selectedTopic}
                  onChange={(event) => {
                    setSelectedTopic(event.target.value)
                    setSession(null)
                    setTopicProgress(null)
                    setNotice('')
                  }}
                  disabled={!selectedWeek || selectedWeek.topics.length === 0}
                  className={inputClass}
                >
                  {selectedWeek?.topics.map((topic) => (
                    <option key={topic} value={topic}>{topic}</option>
                  ))}
                </select>
              </div>
            </div>

            {selectedWeek && (
              <div className="mt-4 rounded-xl border border-blue-500/20 bg-blue-500/10 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-blue-300">
                  Weekly Goal
                </p>
                <p className="mt-2 text-sm text-slate-200">{selectedWeek.goal}</p>
              </div>
            )}

            <button
              onClick={() => void handleStartSession()}
              disabled={startingSession || !selectedWeek || !selectedTopic}
              className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3 font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {startingSession ? (
                <Loader2 size={18} className="animate-spin" />
              ) : (
                <PlayCircle size={18} />
              )}
              Start / Resume Learning Session
            </button>
          </section>
        </>
      )}

      {session && (
        <>
          <section className={cardClass}>
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="text-sm font-medium text-violet-400">
                  3. GENERATE YOUR LEARNING CONTENT
                </p>
                <h2 className="mt-2 text-xl font-semibold text-white">
                  {session.topic_name}
                </h2>
                <p className="mt-1 text-sm text-slate-400">
                  Your AI Tutor creates structured lessons, examples, key concepts,
                  and practice questions.
                </p>
              </div>
              <Sparkles className="text-violet-400" size={26} />
            </div>

            {lessons.length > 0 ? (
              <div className="mt-5 rounded-xl border border-emerald-500/20 bg-emerald-500/10 p-4 text-sm text-emerald-300">
                Your existing learning content is restored. {lessons.length} lessons found.
                Continue from where you left off.
              </div>
            ) : (
              <button
                onClick={() => void handleGenerateLessons()}
                disabled={generatingLessons}
                className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3 font-semibold text-white transition hover:bg-violet-500 disabled:opacity-50"
              >
                {generatingLessons ? (
                  <Loader2 size={18} className="animate-spin" />
                ) : (
                  <Sparkles size={18} />
                )}
                {generatingLessons ? 'Generating AI Lessons...' : 'Generate AI Lessons'}
              </button>
            )}
          </section>

          {lessons.length > 0 && (
            <>
              <section className={cardClass}>
                <div className="mb-5 flex items-center gap-3">
                  <BookOpen className="text-violet-400" />
                  <h2 className="text-lg font-semibold text-white">
                    4. Your Learning Workspace
                  </h2>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="rounded-xl bg-slate-950/70 p-4">
                    <p className="text-sm text-slate-400">Total Lessons</p>
                    <p className="mt-1 text-2xl font-bold text-white">{totalLessons}</p>
                  </div>
                  <div className="rounded-xl bg-slate-950/70 p-4">
                    <p className="text-sm text-slate-400">Completed Lessons</p>
                    <p className="mt-1 text-2xl font-bold text-emerald-400">
                      {completedLessons}
                    </p>
                  </div>
                </div>

                <div className="mt-5">
                  <div className="mb-2 flex justify-between text-sm">
                    <span className="text-slate-400">Learning Progress</span>
                    <span className="font-semibold text-violet-300">
                      {progressPercent}%
                    </span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                    <div
                      className="h-full rounded-full bg-violet-500 transition-all"
                      style={{ width: `${progressPercent}%` }}
                    />
                  </div>
                  <p className="mt-2 text-xs text-slate-400">
                    {completedLessons} of {totalLessons} lessons completed
                  </p>
                </div>

                <div className="mt-6">
                  <label className="mb-2 block text-sm text-slate-300">
                    Select Lesson
                  </label>
                  <select
                    value={selectedLessonIndex}
                    onChange={(event) => setSelectedLessonIndex(Number(event.target.value))}
                    className={inputClass}
                  >
                    {lessons.map((lesson, index) => (
                      <option key={lesson.lesson_id} value={index}>
                        Lesson {lesson.lesson_number}: {lesson.title}
                      </option>
                    ))}
                  </select>
                </div>
              </section>

              {selectedLesson && (
                <>
                  <section className={cardClass}>
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-wide text-violet-400">
                          Lesson {selectedLesson.lesson_number}
                        </p>
                        <h2 className="mt-2 text-2xl font-bold text-white">
                          {selectedLesson.title}
                        </h2>
                      </div>
                      <span className="rounded-full bg-slate-800 px-3 py-1 text-xs text-slate-300">
                        {formatStatus(selectedLesson.status)}
                      </span>
                    </div>

                    <div className="mt-6 space-y-6">
                      <div>
                        <h3 className="flex items-center gap-2 font-semibold text-violet-300">
                          <Target size={17} /> Learning Objective
                        </h3>
                        <p className="mt-2 whitespace-pre-wrap text-sm leading-7 text-slate-300">
                          {selectedLesson.objective}
                        </p>
                      </div>

                      <div>
                        <h3 className="font-semibold text-white">Explanation</h3>
                        <div className="mt-2 whitespace-pre-wrap text-sm leading-7 text-slate-300">
                          {selectedLesson.explanation}
                        </div>
                      </div>

                      <div>
                        <h3 className="font-semibold text-white">Key Concepts</h3>
                        <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-300">
                          {selectedLesson.key_concepts.map((concept, index) => (
                            <li key={`${index}-${concept}`}>{concept}</li>
                          ))}
                        </ul>
                      </div>

                      <div>
                        <h3 className="font-semibold text-white">Examples</h3>
                        <div className="mt-3 space-y-3">
                          {selectedLesson.examples.map((example, index) => (
                            <div
                              key={index}
                              className="rounded-xl border border-slate-700 bg-slate-950/60 p-4"
                            >
                              <p className="mb-2 text-sm font-semibold text-violet-300">
                                Example {index + 1}
                              </p>
                              <p className="whitespace-pre-wrap text-sm leading-7 text-slate-300">
                                {example}
                              </p>
                            </div>
                          ))}
                        </div>
                      </div>

                      <div>
                        <h3 className="font-semibold text-white">Key Takeaways</h3>
                        <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-300">
                          {selectedLesson.key_takeaways.map((takeaway, index) => (
                            <li key={`${index}-${takeaway}`}>{takeaway}</li>
                          ))}
                        </ul>
                      </div>
                    </div>

                    <div className="mt-7 border-t border-slate-700 pt-5">
                      {selectedLesson.status !== 'completed' ? (
                        <button
                          onClick={() => void handleMarkLessonComplete()}
                          disabled={updatingLesson}
                          className="flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-600 px-5 py-3 font-semibold text-white transition hover:bg-emerald-500 disabled:opacity-50"
                        >
                          {updatingLesson ? (
                            <Loader2 size={18} className="animate-spin" />
                          ) : (
                            <CheckCircle2 size={18} />
                          )}
                          Mark Lesson as Completed
                        </button>
                      ) : (
                        <p className="flex items-center gap-2 text-sm text-emerald-400">
                          <CheckCircle2 size={18} /> This lesson is completed.
                        </p>
                      )}
                    </div>
                  </section>

                  <section className={cardClass}>
                    <div className="mb-5 flex items-center gap-3">
                      <MessageSquareText className="text-violet-400" />
                      <h2 className="text-lg font-semibold text-white">
                        5. Practice and Assessment
                      </h2>
                    </div>

                    {selectedLesson.practice_questions.length > 0 ? (
                      <div className="space-y-7">
                        {selectedLesson.practice_questions.map((practice, questionIndex) => {
                          const answerKey = `${selectedLesson.lesson_id}-${questionIndex}`
                          const attempts = getQuestionAttempts(selectedLesson, practice.question)
                          const latestAttempt = attempts[attempts.length - 1]

                          return (
                            <div
                              key={`${selectedLesson.lesson_id}-${questionIndex}`}
                              className="border-b border-slate-700 pb-6 last:border-0 last:pb-0"
                            >
                              <h3 className="font-semibold text-white">
                                Question {questionIndex + 1}
                              </h3>
                              <p className="mt-2 text-sm leading-7 text-slate-300">
                                {practice.question}
                              </p>

                              <button
                                onClick={() =>
                                  setExpandedHints((previous) => ({
                                    ...previous,
                                    [questionIndex]: !previous[questionIndex],
                                  }))
                                }
                                className="mt-3 flex items-center gap-2 text-sm text-violet-300 hover:text-violet-200"
                              >
                                <CircleHelp size={16} />
                                {expandedHints[questionIndex] ? 'Hide hint' : 'Need a hint?'}
                                {expandedHints[questionIndex] ? (
                                  <ChevronUp size={15} />
                                ) : (
                                  <ChevronDown size={15} />
                                )}
                              </button>

                              {expandedHints[questionIndex] && (
                                <div className="mt-2 rounded-lg bg-blue-500/10 p-3 text-sm text-blue-200">
                                  {practice.hint}
                                </div>
                              )}

                              <label className="mb-2 mt-4 block text-sm text-slate-300">
                                Your Answer
                              </label>
                              <textarea
                                value={answers[answerKey] ?? ''}
                                onChange={(event) =>
                                  setAnswers((previous) => ({
                                    ...previous,
                                    [answerKey]: event.target.value,
                                  }))
                                }
                                rows={5}
                                placeholder="Write your technical answer here..."
                                className={inputClass}
                              />

                              <button
                                onClick={() => void handleSubmitAnswer(questionIndex)}
                                disabled={submittingQuestion !== null}
                                className="mt-3 flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-violet-500 disabled:opacity-50"
                              >
                                {submittingQuestion === questionIndex ? (
                                  <Loader2 size={17} className="animate-spin" />
                                ) : (
                                  <Sparkles size={17} />
                                )}
                                Submit Answer for AI Evaluation
                              </button>

                              {attempts.length > 0 && (
                                <div className="mt-5">
                                  <button
                                    onClick={() =>
                                      setExpandedAttempts((previous) => ({
                                        ...previous,
                                        [questionIndex]: !previous[questionIndex],
                                      }))
                                    }
                                    className="flex w-full items-center justify-between text-left text-sm font-semibold text-slate-200"
                                  >
                                    Assessment History ({attempts.length} attempt
                                    {attempts.length === 1 ? '' : 's'})
                                    {expandedAttempts[questionIndex] ? (
                                      <ChevronUp size={17} />
                                    ) : (
                                      <ChevronDown size={17} />
                                    )}
                                  </button>

                                  {expandedAttempts[questionIndex] && (
                                    <div className="mt-3 space-y-3">
                                      {attempts.map((attempt, attemptIndex) => (
                                        <div
                                          key={attempt.attempt_id}
                                          className="rounded-xl border border-slate-700 bg-slate-950/60 p-4"
                                        >
                                          <div className="flex flex-wrap items-center justify-between gap-2">
                                            <p className="font-semibold text-white">
                                              Attempt {attemptIndex + 1}
                                              {attempt === latestAttempt ? ' · Latest' : ''}
                                            </p>
                                            <span className="rounded-lg bg-violet-500/15 px-3 py-1 text-sm font-semibold text-violet-300">
                                              Score: {attempt.score}/10
                                            </span>
                                          </div>
                                          <p className="mt-2 text-xs text-slate-500">
                                            {new Date(attempt.created_at).toLocaleString()}
                                          </p>
                                          <h4 className="mt-4 text-sm font-semibold text-slate-200">
                                            Your Answer
                                          </h4>
                                          <p className="mt-1 whitespace-pre-wrap text-sm text-slate-300">
                                            {attempt.learner_answer}
                                          </p>
                                          <h4 className="mt-4 text-sm font-semibold text-slate-200">
                                            AI Feedback
                                          </h4>
                                          <p className="mt-1 whitespace-pre-wrap text-sm text-slate-300">
                                            {attempt.feedback}
                                          </p>
                                          <div className="mt-4 grid gap-4 sm:grid-cols-2">
                                            <div>
                                              <h4 className="text-sm font-semibold text-emerald-300">
                                                Strengths
                                              </h4>
                                              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-300">
                                                {attempt.strengths.map((item, index) => (
                                                  <li key={index}>{item}</li>
                                                ))}
                                              </ul>
                                            </div>
                                            <div>
                                              <h4 className="text-sm font-semibold text-amber-300">
                                                Areas to Improve
                                              </h4>
                                              <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-300">
                                                {attempt.improvement_areas.map((item, index) => (
                                                  <li key={index}>{item}</li>
                                                ))}
                                              </ul>
                                            </div>
                                          </div>
                                        </div>
                                      ))}
                                    </div>
                                  )}
                                </div>
                              )}
                            </div>
                          )
                        })}
                      </div>
                    ) : (
                      <p className="text-sm text-slate-400">
                        No practice questions available for this lesson.
                      </p>
                    )}
                  </section>
                </>
              )}

              <section className={cardClass}>
                <div className="mb-5 flex items-center gap-3">
                  <Clock3 className="text-violet-400" />
                  <h2 className="text-lg font-semibold text-white">
                    6. Learning Progress
                  </h2>
                </div>

                <div className="grid gap-4 sm:grid-cols-3">
                  <div className="rounded-xl bg-slate-950/70 p-4">
                    <p className="text-sm text-slate-400">Total Lessons</p>
                    <p className="mt-1 text-2xl font-bold text-white">{totalLessons}</p>
                  </div>
                  <div className="rounded-xl bg-slate-950/70 p-4">
                    <p className="text-sm text-slate-400">Completed</p>
                    <p className="mt-1 text-2xl font-bold text-emerald-400">
                      {completedLessons}
                    </p>
                  </div>
                  <div className="rounded-xl bg-slate-950/70 p-4">
                    <p className="text-sm text-slate-400">Remaining</p>
                    <p className="mt-1 text-2xl font-bold text-white">
                      {totalLessons - completedLessons}
                    </p>
                  </div>
                </div>

                <button
                  onClick={() => void handleLoadProgress()}
                  disabled={loadingProgress}
                  className="mt-5 flex items-center gap-2 rounded-xl border border-slate-600 px-4 py-2 text-sm font-medium text-slate-200 transition hover:bg-slate-800 disabled:opacity-50"
                >
                  {loadingProgress ? (
                    <Loader2 size={16} className="animate-spin" />
                  ) : (
                    <RefreshCw size={16} />
                  )}
                  Refresh Topic Progress
                </button>

                {topicProgress && (
                  <div className="mt-4 rounded-xl border border-slate-700 bg-slate-950/60 p-4">
                    <p className="text-sm text-slate-300">
                      <strong>Status:</strong> {formatStatus(topicProgress.status)}
                    </p>
                    <p className="mt-2 text-sm text-slate-300">
                      <strong>Latest Assessment Score:</strong>{' '}
                      {topicProgress.latest_score !== null
                        ? `${topicProgress.latest_score}/10`
                        : 'Not available'}
                    </p>
                    <p className="mt-2 text-sm text-slate-400">
                      {topicProgress.lessons_completed} of {topicProgress.total_lessons} lessons completed
                    </p>
                  </div>
                )}

                <div className="mt-6 border-t border-slate-700 pt-5">
                  {completedLessons === totalLessons && totalLessons > 0 ? (
                    session.status === 'completed' ? (
                      <p className="flex items-center gap-2 text-sm text-emerald-400">
                        <CheckCircle2 size={18} /> This learning session is completed.
                      </p>
                    ) : (
                      <>
                        <p className="mb-4 text-sm text-emerald-300">
                          Congratulations! You have completed all lessons.
                        </p>
                        <button
                          onClick={() => void handleCompleteSession()}
                          disabled={completingSession}
                          className="flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-600 px-5 py-3 font-semibold text-white transition hover:bg-emerald-500 disabled:opacity-50"
                        >
                          {completingSession ? (
                            <Loader2 size={18} className="animate-spin" />
                          ) : (
                            <CheckCircle2 size={18} />
                          )}
                          Complete Learning Session
                        </button>
                      </>
                    )
                  ) : (
                    <p className="text-sm text-slate-400">
                      Complete all lessons to finish this learning session.
                    </p>
                  )}
                </div>
              </section>
            </>
          )}
        </>
      )}
    </div>
  )
}
