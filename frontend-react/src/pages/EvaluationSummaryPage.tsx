
import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  ArrowLeft,
  Award,
  CheckCircle2,
  AlertCircle,
  Lightbulb,
  Loader2,
  Target,
  BookOpen,
} from 'lucide-react'
import {
  getInterviewEvaluationSummary,
  type InterviewEvaluationSummary,
} from '../services/interviewService'

export default function EvaluationSummaryPage() {
  const { interviewId } = useParams<{ interviewId: string }>()
  const navigate = useNavigate()

  const [summary, setSummary] =
    useState<InterviewEvaluationSummary | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!interviewId) return

    const fetchSummary = async () => {
      try {
        setLoading(true)
        setError('')
        const result = await getInterviewEvaluationSummary(interviewId)
        setSummary(result)
      } catch (err) {
        console.error('Failed to fetch evaluation summary:', err)
        setError('Unable to load the evaluation summary. Please try again.')
      } finally {
        setLoading(false)
      }
    }

    void fetchSummary()
  }, [interviewId])

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center text-slate-400">
        <Loader2 className="mr-3 animate-spin" size={20} />
        Loading evaluation summary...
      </div>
    )
  }

  if (error || !summary) {
    return (
      <div className="space-y-4 p-6">
        <p className="text-red-400">
          {error || 'Evaluation summary not found.'}
        </p>
        <button
          onClick={() => navigate('/history')}
          className="rounded-xl bg-violet-600 px-4 py-2 text-sm font-semibold text-white"
        >
          Back to Interviews
        </button>
      </div>
    )
  }

  const metrics = [
    {
      label: 'Overall Score',
      value: summary.overall_score,
      icon: Award,
    },
    {
      label: 'Technical Accuracy',
      value: summary.technical_accuracy,
      icon: Target,
    },
    {
      label: 'Explanation Quality',
      value: summary.explanation_quality,
      icon: BookOpen,
    },
  ]

  return (
    <div className="mx-auto max-w-6xl space-y-8 p-6 lg:p-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-violet-400">
            INTERVIEW PERFORMANCE
          </p>
          <h1 className="mt-2 text-3xl font-bold text-slate-900 dark:text-white">
            Evaluation Summary
          </h1>
          <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
            Your consolidated AI interview feedback
          </p>
        </div>

        <button
          onClick={() => navigate(`/interview/${interviewId}`)}
          className="flex items-center gap-2 rounded-xl border border-slate-300 px-4 py-2 text-sm text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800"
        >
          <ArrowLeft size={16} />
          Back to Interview
        </button>
      </div>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-violet-500/30 bg-violet-500/10 p-5">
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Questions Submitted
          </p>
          <p className="mt-3 text-3xl font-bold text-violet-500">
            {summary.total_questions}
          </p>
        </div>

        <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/5 p-5">
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Evaluated Questions
          </p>
          <p className="mt-3 text-3xl font-bold text-emerald-500">
            {summary.evaluated_questions}
          </p>
        </div>

        {metrics.map((metric) => {
          const Icon = metric.icon

          return (
            <div
              key={metric.label}
              className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-900/70"
            >
              <div className="flex items-center gap-2 text-slate-500 dark:text-slate-400">
                <Icon size={17} className="text-violet-400" />
                <p className="text-sm">{metric.label}</p>
              </div>
              <p className="mt-3 text-3xl font-bold text-slate-900 dark:text-white">
                {metric.value}
              </p>
            </div>
          )
        })}
      </section>

      {summary.evaluated_questions === 0 && (
        <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-4 text-sm text-amber-500">
          No answers have been evaluated yet. Evaluate your submitted answers
          to generate a meaningful performance summary.
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-2xl border border-emerald-500/20 bg-emerald-500/5 p-6">
          <h2 className="mb-5 flex items-center gap-2 text-lg font-semibold text-emerald-500">
            <CheckCircle2 size={20} />
            Your Strengths
          </h2>

          {summary.strengths.length > 0 ? (
            <ul className="space-y-3">
              {summary.strengths.map((item, index) => (
                <li
                  key={index}
                  className="text-sm leading-6 text-slate-700 dark:text-slate-300"
                >
                  • {item}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-slate-500 dark:text-slate-400">
              No strengths available yet.
            </p>
          )}
        </section>

        <section className="rounded-2xl border border-red-500/20 bg-red-500/5 p-6">
          <h2 className="mb-5 flex items-center gap-2 text-lg font-semibold text-red-400">
            <AlertCircle size={20} />
            Areas to Improve
          </h2>

          {summary.weaknesses.length > 0 ? (
            <ul className="space-y-3">
              {summary.weaknesses.map((item, index) => (
                <li
                  key={index}
                  className="text-sm leading-6 text-slate-700 dark:text-slate-300"
                >
                  • {item}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-slate-500 dark:text-slate-400">
              No weaknesses available yet.
            </p>
          )}
        </section>
      </div>

      <section className="rounded-2xl border border-amber-500/20 bg-amber-500/5 p-6">
        <h2 className="mb-5 flex items-center gap-2 text-lg font-semibold text-amber-500">
          <Lightbulb size={20} />
          Recommended Improvements
        </h2>

        {summary.improvement_suggestions.length > 0 ? (
          <ul className="space-y-3">
            {summary.improvement_suggestions.map((item, index) => (
              <li
                key={index}
                className="text-sm leading-6 text-slate-700 dark:text-slate-300"
              >
                {index + 1}. {item}
              </li>
            ))}
          </ul>
        ) : (
          <p className="text-sm text-slate-500 dark:text-slate-400">
            No improvement suggestions available yet.
          </p>
        )}
      </section>
    </div>
  )
}
