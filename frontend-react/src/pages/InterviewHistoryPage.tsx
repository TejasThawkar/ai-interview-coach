
import { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Search,
  Clock3,
  CheckCircle2,
  Play,
  ChartNoAxesCombined,
  CalendarDays,
  Loader2,
  AlertCircle,
  BriefcaseBusiness,
  RefreshCw,
} from 'lucide-react'
import {
  getAllInterviews,
  resumeInterview,
  type Interview,
} from '../services/interviewService'

type StatusFilter = 'all' | 'in_progress' | 'completed'

export default function InterviewHistoryPage() {
  const navigate = useNavigate()

  const [interviews, setInterviews] = useState<Interview[]>([])
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState<StatusFilter>('all')
  const [loading, setLoading] = useState(true)
  const [resumingId, setResumingId] = useState<string | null>(null)
  const [error, setError] = useState('')

  const loadInterviews = async () => {
    try {
      setLoading(true)
      setError('')
      const result = await getAllInterviews()
      setInterviews(result)
    } catch (err) {
      console.error('Failed to load interviews:', err)
      setError('Unable to load interview history. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadInterviews()
  }, [])

  const filteredInterviews = useMemo(() => {
    return interviews.filter((interview) => {
      const matchesSearch =
        interview.domain.toLowerCase().includes(search.toLowerCase()) ||
        interview.experience.toLowerCase().includes(search.toLowerCase()) ||
        interview.interview_id.toLowerCase().includes(search.toLowerCase())

      const matchesStatus =
        statusFilter === 'all' || interview.status === statusFilter

      return matchesSearch && matchesStatus
    })
  }, [interviews, search, statusFilter])

  const inProgressCount = interviews.filter(
    (item) => item.status === 'in_progress',
  ).length

  const completedCount = interviews.filter(
    (item) => item.status === 'completed',
  ).length

  const formatDate = (date: string | null) => {
    if (!date) return 'Not completed'

    return new Date(date).toLocaleString('en-IN', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  const handleResume = async (interviewId: string) => {
    try {
      setResumingId(interviewId)
      setError('')

      const result = await resumeInterview(interviewId)

      sessionStorage.setItem(
        `interview-question-${interviewId}`,
        result.current_question,
      )

      navigate(`/interview/${interviewId}`)
    } catch (err) {
      console.error('Failed to resume interview:', err)
      setError('Unable to resume this interview. Please try again.')
    } finally {
      setResumingId(null)
    }
  }

  return (
    <div className="mx-auto max-w-7xl space-y-7 p-6 lg:p-8">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-violet-400">
            Your preparation
          </p>
          <h1 className="mt-2 text-2xl font-bold text-white">
            Interview History
          </h1>
          <p className="mt-1 text-sm text-slate-400">
            Review and continue your previous interview sessions.
          </p>
        </div>

        <button
          onClick={() => navigate('/interview')}
          className="rounded-xl bg-violet-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-violet-500"
        >
          + New Interview
        </button>
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-slate-700 bg-slate-900/70 p-5">
          <div className="flex items-center gap-3 text-slate-400">
            <BriefcaseBusiness size={18} />
            <span className="text-sm">Total Interviews</span>
          </div>
          <p className="mt-3 text-3xl font-bold text-white">
            {interviews.length}
          </p>
        </div>

        <div className="rounded-2xl border border-amber-500/20 bg-amber-500/5 p-5">
          <div className="flex items-center gap-3 text-amber-400">
            <Clock3 size={18} />
            <span className="text-sm">In Progress</span>
          </div>
          <p className="mt-3 text-3xl font-bold text-white">
            {inProgressCount}
          </p>
        </div>

        <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/5 p-5">
          <div className="flex items-center gap-3 text-emerald-400">
            <CheckCircle2 size={18} />
            <span className="text-sm">Completed</span>
          </div>
          <p className="mt-3 text-3xl font-bold text-white">
            {completedCount}
          </p>
        </div>
      </div>

      {/* Search and filters */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="relative w-full sm:max-w-md">
          <Search
            size={18}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500"
          />
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search by domain, experience or ID..."
            className="w-full rounded-xl border border-slate-700 bg-slate-900 py-3 pl-10 pr-4 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-violet-500"
          />
        </div>

        <div className="flex flex-wrap gap-2">
          {(['all', 'in_progress', 'completed'] as StatusFilter[]).map(
            (filter) => (
              <button
                key={filter}
                onClick={() => setStatusFilter(filter)}
                className={`rounded-xl px-4 py-2.5 text-sm font-medium transition ${
                  statusFilter === filter
                    ? 'bg-violet-600 text-white'
                    : 'border border-slate-700 bg-slate-900 text-slate-400 hover:text-white'
                }`}
              >
                {filter === 'all'
                  ? 'All'
                  : filter === 'in_progress'
                    ? 'In Progress'
                    : 'Completed'}
              </button>
            ),
          )}

          <button
            onClick={() => void loadInterviews()}
            disabled={loading}
            title="Refresh history"
            className="rounded-xl border border-slate-700 bg-slate-900 p-2.5 text-slate-400 transition hover:text-white disabled:opacity-50"
          >
            <RefreshCw size={18} className={loading ? 'animate-spin' : ''} />
          </button>
        </div>
      </div>

      {/* Error */}
      {error && (
        <div className="flex items-center gap-3 rounded-xl border border-red-500/20 bg-red-500/10 p-4 text-sm text-red-400">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      {/* Loading */}
      {loading ? (
        <div className="flex min-h-60 items-center justify-center gap-3 text-slate-400">
          <Loader2 size={22} className="animate-spin" />
          Loading interview history...
        </div>
      ) : filteredInterviews.length === 0 ? (
        <div className="rounded-2xl border border-slate-700 bg-slate-900/60 px-6 py-16 text-center">
          <BriefcaseBusiness
            size={36}
            className="mx-auto text-slate-500"
          />
          <h3 className="mt-4 text-lg font-semibold text-white">
            No interviews found
          </h3>
          <p className="mt-2 text-sm text-slate-400">
            {search || statusFilter !== 'all'
              ? 'Try changing your search or status filter.'
              : 'Start your first interview to see it here.'}
          </p>
          {!search && statusFilter === 'all' && (
            <button
              onClick={() => navigate('/interview')}
              className="mt-5 rounded-xl bg-violet-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-violet-500"
            >
              Start Interview
            </button>
          )}
        </div>
      ) : (
        <div className="space-y-4">
          <p className="text-sm text-slate-400">
            Showing {filteredInterviews.length} of {interviews.length} interviews
          </p>

          {filteredInterviews.map((interview) => {
            const isCompleted = interview.status === 'completed'
            const isResuming = resumingId === interview.interview_id

            return (
              <div
                key={interview.interview_id}
                className="rounded-2xl border border-slate-700 bg-slate-900/70 p-5 transition hover:border-violet-500/40 sm:p-6"
              >
                <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-3">
                      <h3 className="text-base font-semibold text-white">
                        {interview.domain}
                      </h3>

                      <span
                        className={`rounded-full px-3 py-1 text-xs font-medium ${
                          isCompleted
                            ? 'bg-emerald-500/10 text-emerald-400'
                            : 'bg-amber-500/10 text-amber-400'
                        }`}
                      >
                        {isCompleted ? 'Completed' : 'In Progress'}
                      </span>
                    </div>

                    <div className="mt-3 flex flex-wrap gap-x-5 gap-y-2 text-sm text-slate-400">
                      <span>Experience: {interview.experience}</span>
                      <span className="flex items-center gap-1.5">
                        <CalendarDays size={15} />
                        Started: {formatDate(interview.created_at)}
                      </span>
                      {isCompleted && interview.completed_at && (
                        <span>
                          Completed: {formatDate(interview.completed_at)}
                        </span>
                      )}
                    </div>

                    <p className="mt-3 truncate text-xs text-slate-500">
                      ID: {interview.interview_id}
                    </p>
                  </div>

                  <div className="flex shrink-0 flex-wrap gap-2">
                    {isCompleted ? (
                      <button
                        onClick={() =>
                          navigate(`/evaluations/${interview.interview_id}`)
                        }
                        className="flex items-center gap-2 rounded-xl border border-violet-500/30 bg-violet-500/10 px-4 py-2.5 text-sm font-medium text-violet-300 transition hover:bg-violet-500/20"
                      >
                        <ChartNoAxesCombined size={16} />
                        View Evaluation
                      </button>
                    ) : (
                      <button
                        onClick={() => void handleResume(interview.interview_id)}
                        disabled={resumingId !== null}
                        className="flex items-center gap-2 rounded-xl bg-violet-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
                      >
                        {isResuming ? (
                          <Loader2 size={16} className="animate-spin" />
                        ) : (
                          <Play size={16} />
                        )}
                        {isResuming ? 'Resuming...' : 'Resume Interview'}
                      </button>
                    )}
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
