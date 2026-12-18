
import { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Search,
  ClipboardCheck,
  Star,
  Eye,
  Loader2,
  AlertCircle,
  RefreshCw,
} from 'lucide-react'
import {
  getAllInterviews,
  getInterviewEvaluationSummary,
  type Interview,
  type InterviewEvaluationSummary,
} from '../services/interviewService'

interface EvaluationRecord {
  interview: Interview
  summary: InterviewEvaluationSummary | null
}

export default function EvaluationsPage() {
  const navigate = useNavigate()

  const [records, setRecords] = useState<EvaluationRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState<'all' | 'evaluated' | 'pending'>('all')

  const loadEvaluations = async () => {
    try {
      setLoading(true)
      setError('')

      const interviews = await getAllInterviews()

      const completedInterviews = interviews.filter(
        (interview) => interview.status.toLowerCase() === 'completed'
      )

      const results = await Promise.all(
        completedInterviews.map(async (interview) => {
          try {
            const summary = await getInterviewEvaluationSummary(
              interview.interview_id
            )

            return { interview, summary }
          } catch {
            return { interview, summary: null }
          }
        })
      )

      setRecords(results)
    } catch {
      setError('Unable to load evaluations. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void loadEvaluations()
  }, [])

  const evaluatedCount = records.filter(
    (record) => (record.summary?.evaluated_questions ?? 0) > 0
  ).length

  const averageScore = useMemo(() => {
    const evaluated = records.filter(
      (record) => (record.summary?.evaluated_questions ?? 0) > 0
    )

    if (!evaluated.length) return 0

    const total = evaluated.reduce(
      (sum, record) => sum + (record.summary?.overall_score ?? 0),
      0
    )

    return total / evaluated.length
  }, [records])

  const filteredRecords = records.filter((record) => {
    const matchesSearch = [
      record.interview.domain,
      record.interview.experience,
      record.interview.interview_id,
    ]
      .join(' ')
      .toLowerCase()
      .includes(search.toLowerCase())

    const isEvaluated = (record.summary?.evaluated_questions ?? 0) > 0

    const matchesFilter =
      filter === 'all' ||
      (filter === 'evaluated' && isEvaluated) ||
      (filter === 'pending' && !isEvaluated)

    return matchesSearch && matchesFilter
  })

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-violet-500">
            Performance
          </p>
          <h1 className="mt-1 text-2xl font-bold text-slate-900 dark:text-white">
            Evaluations
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Review your interview performance and track your progress.
          </p>
        </div>

        <button
          onClick={() => void loadEvaluations()}
          disabled={loading}
          className="flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-2 text-sm text-slate-700 hover:bg-slate-100 disabled:opacity-50 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
        >
          <RefreshCw size={15} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-500">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <StatCard
          label="Completed Interviews"
          value={records.length}
          icon={<ClipboardCheck size={19} />}
        />
        <StatCard
          label="Evaluated Interviews"
          value={evaluatedCount}
          icon={<Star size={19} />}
        />
        <StatCard
          label="Average Score"
          value={`${averageScore.toFixed(1)}/10`}
          icon={<Star size={19} />}
        />
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="relative w-full max-w-sm">
          <Search
            size={17}
            className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400"
          />
          <input
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search by domain, experience or ID..."
            className="w-full rounded-lg border border-slate-300 bg-white py-2.5 pl-10 pr-3 text-sm text-slate-900 outline-none focus:border-violet-500 dark:border-slate-700 dark:bg-slate-900 dark:text-white"
          />
        </div>

        <div className="flex gap-2">
          {(['all', 'evaluated', 'pending'] as const).map((value) => (
            <button
              key={value}
              onClick={() => setFilter(value)}
              className={`rounded-lg px-4 py-2 text-sm capitalize ${
                filter === value
                  ? 'bg-violet-600 text-white'
                  : 'border border-slate-300 text-slate-600 dark:border-slate-700 dark:text-slate-300'
              }`}
            >
              {value}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center gap-3 py-16 text-slate-500">
          <Loader2 className="animate-spin" size={22} />
          Loading evaluations...
        </div>
      ) : filteredRecords.length === 0 ? (
        <div className="rounded-xl border border-slate-200 py-14 text-center dark:border-slate-800">
          <ClipboardCheck className="mx-auto mb-3 text-slate-400" size={32} />
          <h3 className="font-semibold text-slate-900 dark:text-white">
            No evaluations found
          </h3>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Try changing your search or filter.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {filteredRecords.map(({ interview, summary }) => {
            const isEvaluated = (summary?.evaluated_questions ?? 0) > 0

            return (
              <div
                key={interview.interview_id}
                className="flex flex-wrap items-center justify-between gap-4 rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900"
              >
                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="font-semibold text-slate-900 dark:text-white">
                      {interview.domain}
                    </h3>
                    <span
                      className={`rounded-full px-2.5 py-1 text-xs ${
                        isEvaluated
                          ? 'bg-emerald-500/10 text-emerald-500'
                          : 'bg-amber-500/10 text-amber-500'
                      }`}
                    >
                      {isEvaluated ? 'Evaluated' : 'Pending evaluation'}
                    </span>
                  </div>

                  <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
                    Experience: {interview.experience}
                  </p>

                  <p className="mt-1 truncate text-xs text-slate-400">
                    ID: {interview.interview_id}
                  </p>
                </div>

                <div className="flex items-center gap-5">
                  <div className="text-right">
                    <p className="text-xs text-slate-500">Overall Score</p>
                    <p className="mt-1 text-xl font-bold text-slate-900 dark:text-white">
                      {isEvaluated
                        ? `${summary?.overall_score ?? 0}/10`
                        : 'N/A'}
                    </p>
                    <p className="text-xs text-slate-400">
                      {summary?.evaluated_questions ?? 0} questions evaluated
                    </p>
                  </div>

                  <button
                    onClick={() =>
                      navigate(`/evaluations/${interview.interview_id}`)
                    }
                    className="flex items-center gap-2 rounded-lg bg-violet-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-violet-700"
                  >
                    <Eye size={16} />
                    View Report
                  </button>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}

function StatCard({
  label,
  value,
  icon,
}: {
  label: string
  value: string | number
  icon: React.ReactNode
}) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-500 dark:text-slate-400">{label}</p>
        <span className="text-violet-500">{icon}</span>
      </div>
      <p className="mt-3 text-2xl font-bold text-slate-900 dark:text-white">
        {value}
      </p>
    </div>
  )
}
