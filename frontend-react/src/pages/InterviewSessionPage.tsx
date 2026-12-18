
import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  ArrowLeft,
  Bot,
  Loader2,
  Send,
  User,
  Sparkles,
  CheckCircle2,
  AlertCircle,
  Lightbulb,
} from 'lucide-react'
import {
  evaluateAnswer,
  getInterviewHistory,
  submitAnswer,
  type Evaluation,
} from '../services/interviewService'

interface PreviousAnswer {
  answerId: string
  question: string
  answer: string
  evaluation: Evaluation | null
}

export default function InterviewSessionPage() {
  const { interviewId } = useParams<{ interviewId: string }>()
  const navigate = useNavigate()

  const [question, setQuestion] = useState(
    () => sessionStorage.getItem(`interview-question-${interviewId}`) || '',
  )
  const [restoring, setRestoring] = useState(false)
  const [answer, setAnswer] = useState('')
  const [questionNumber, setQuestionNumber] = useState(1)
  const [submitting, setSubmitting] = useState(false)
  const [evaluatingAnswerId, setEvaluatingAnswerId] = useState<string | null>(null)
  const [error, setError] = useState('')
  const [previousAnswers, setPreviousAnswers] = useState<PreviousAnswer[]>([])

  useEffect(() => {
    if (!interviewId) return

    const restoreSession = async () => {
      try {
        setRestoring(true)
        setError('')

        const result = await getInterviewHistory(interviewId)

        setQuestion(result.current_question)

        sessionStorage.setItem(
          `interview-question-${interviewId}`,
          result.current_question,
        )

        setPreviousAnswers(
          result.answer_history.map((item) => ({
            answerId: item.answer_id,
            question: item.question,
            answer: item.candidate_answer,
            evaluation: item.evaluation,
          })),
        )

        setQuestionNumber(result.answer_history.length + 1)
      } catch (err) {
        console.error('Failed to restore interview:', err)
        setError('Unable to restore this interview session. Please try again.')
      } finally {
        setRestoring(false)
      }
    }

    void restoreSession()
  }, [interviewId])

  const handleSubmit = async () => {
    if (!interviewId || !answer.trim()) {
      setError('Please enter your answer before submitting.')
      return
    }

    try {
      setSubmitting(true)
      setError('')

      const result = await submitAnswer(interviewId, {
        candidate_answer: answer.trim(),
      })

      setPreviousAnswers((previous) => [
        ...previous,
        {
          answerId: result.answer_id,
          question: result.question,
          answer: result.candidate_answer,
          evaluation: null,
        },
      ])

      setQuestion(result.next_question)

      sessionStorage.setItem(
        `interview-question-${interviewId}`,
        result.next_question,
      )

      setQuestionNumber((previous) => previous + 1)
      setAnswer('')
    } catch (err) {
      console.error('Answer submission failed:', err)
      setError('Unable to submit your answer. Please try again.')
    } finally {
      setSubmitting(false)
    }
  }

  const handleEvaluate = async (answerId: string) => {
    if (!interviewId) return

    try {
      setEvaluatingAnswerId(answerId)
      setError('')

      const result = await evaluateAnswer(interviewId, answerId)

      setPreviousAnswers((previous) =>
        previous.map((item) =>
          item.answerId === answerId
            ? { ...item, evaluation: result.evaluation }
            : item,
        ),
      )
    } catch (err) {
      console.error('Answer evaluation failed:', err)
      setError('Unable to evaluate this answer. Please try again.')
    } finally {
      setEvaluatingAnswerId(null)
    }
  }

  if (!interviewId) {
    return <div className="p-8 text-red-400">Invalid interview session.</div>
  }

  if (restoring) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center text-slate-400">
        <Loader2 className="mr-3 animate-spin" size={20} />
        Restoring your interview session...
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-5xl space-y-8 p-6 lg:p-8">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-violet-400">
            AI MOCK INTERVIEW
          </p>
          <h1 className="mt-2 text-3xl font-bold text-white">
            Interview Session
          </h1>
          <p className="mt-2 text-sm text-slate-400">
            Question {questionNumber}
          </p>
        </div>

        <button
          onClick={() => navigate('/interview')}
          className="flex items-center gap-2 rounded-xl border border-slate-700 px-4 py-2 text-sm text-slate-300 hover:bg-slate-800"
        >
          <ArrowLeft size={16} />
          Exit Interview
        </button>
      </div>

      <motion.section
        key={questionNumber}
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="rounded-2xl border border-violet-500/30 bg-slate-900/80 p-6 lg:p-8"
      >
        <div className="mb-5 flex items-center gap-3">
          <div className="rounded-xl bg-violet-500/15 p-3">
            <Bot className="text-violet-400" size={24} />
          </div>
          <div>
            <h2 className="font-semibold text-white">AI Interviewer</h2>
            <p className="text-xs text-slate-400">Your next question</p>
          </div>
        </div>

        {question ? (
          <p className="text-lg leading-8 text-slate-200">{question}</p>
        ) : (
          <p className="text-sm text-amber-400">
            The question is not available. Please start a new interview.
          </p>
        )}
      </motion.section>

      <section className="space-y-4 rounded-2xl border border-slate-700/60 bg-slate-900/70 p-6">
        <div className="flex items-center gap-3">
          <User className="text-violet-400" />
          <h2 className="text-lg font-semibold text-white">Your Answer</h2>
        </div>

        <textarea
          value={answer}
          onChange={(event) => setAnswer(event.target.value)}
          placeholder="Type your answer here. Explain your approach with examples..."
          rows={8}
          disabled={submitting || !question}
          className="w-full resize-y rounded-xl border border-slate-700 bg-slate-950 p-4 text-sm leading-6 text-white outline-none placeholder:text-slate-500 focus:border-violet-500 disabled:opacity-50"
        />

        {error && (
          <p className="rounded-lg bg-red-500/10 p-3 text-sm text-red-400">
            {error}
          </p>
        )}

        <div className="flex justify-end">
          <button
            onClick={handleSubmit}
            disabled={submitting || !answer.trim() || !question}
            className="flex items-center gap-2 rounded-xl bg-violet-600 px-6 py-3 font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {submitting ? (
              <>
                <Loader2 className="animate-spin" size={18} />
                Submitting...
              </>
            ) : (
              <>
                Submit Answer
                <Send size={17} />
              </>
            )}
          </button>
        </div>
      </section>

      {previousAnswers.length > 0 && (
        <section className="space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <h2 className="text-lg font-semibold text-white">
                Previous Answers ({previousAnswers.length})
            </h2>

            <button
                onClick={() => navigate(`/evaluations/${interviewId}`)}
                className="flex items-center gap-2 rounded-xl bg-violet-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-violet-500"
            >
                <Sparkles size={16} />
                View Evaluation Summary
            </button>
            </div>

          {previousAnswers.map((item, index) => (
            <div
              key={item.answerId}
              className="space-y-5 rounded-xl border border-slate-700 bg-slate-900/60 p-5"
            >
              <div>
                <p className="mb-2 text-sm font-medium text-violet-300">
                  Question {index + 1}
                </p>
                <p className="mb-4 text-sm leading-6 text-slate-300">
                  {item.question}
                </p>
                <p className="text-sm leading-6 text-slate-400">
                  {item.answer}
                </p>
              </div>

              {!item.evaluation ? (
                <button
                  onClick={() => handleEvaluate(item.answerId)}
                  disabled={evaluatingAnswerId !== null}
                  className="flex items-center gap-2 rounded-xl border border-violet-500/40 bg-violet-500/10 px-4 py-2.5 text-sm font-semibold text-violet-300 transition hover:bg-violet-500/20 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {evaluatingAnswerId === item.answerId ? (
                    <>
                      <Loader2 size={16} className="animate-spin" />
                      Evaluating Answer...
                    </>
                  ) : (
                    <>
                      <Sparkles size={16} />
                      Evaluate Answer
                    </>
                  )}
                </button>
              ) : (
                <div className="space-y-5 border-t border-slate-700 pt-5">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="text-emerald-400" size={20} />
                    <h3 className="font-semibold text-white">
                      AI Evaluation
                    </h3>
                  </div>

                  <div className="grid gap-4 sm:grid-cols-3">
                    {[
                      {
                        label: 'Overall Score',
                        value: item.evaluation.score,
                      },
                      {
                        label: 'Technical Accuracy',
                        value: item.evaluation.technical_accuracy,
                      },
                      {
                        label: 'Explanation Quality',
                        value: item.evaluation.explanation_quality,
                      },
                    ].map((metric) => (
                      <div
                        key={metric.label}
                        className="rounded-xl border border-slate-700 bg-slate-950/70 p-4"
                      >
                        <p className="text-xs text-slate-400">
                          {metric.label}
                        </p>
                        <p className="mt-2 text-2xl font-bold text-violet-300">
                          {metric.value}
                        </p>
                      </div>
                    ))}
                  </div>

                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4">
                      <h4 className="mb-3 flex items-center gap-2 font-semibold text-emerald-400">
                        <CheckCircle2 size={17} />
                        Strengths
                      </h4>
                      <ul className="space-y-2 text-sm leading-6 text-slate-300">
                        {item.evaluation.strengths.map((strength, i) => (
                          <li key={i}>• {strength}</li>
                        ))}
                      </ul>
                    </div>

                    <div className="rounded-xl border border-red-500/20 bg-red-500/5 p-4">
                      <h4 className="mb-3 flex items-center gap-2 font-semibold text-red-400">
                        <AlertCircle size={17} />
                        Weaknesses
                      </h4>
                      <ul className="space-y-2 text-sm leading-6 text-slate-300">
                        {item.evaluation.weaknesses.map((weakness, i) => (
                          <li key={i}>• {weakness}</li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  <div className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-4">
                    <h4 className="mb-3 flex items-center gap-2 font-semibold text-amber-400">
                      <Lightbulb size={17} />
                      Improvement Suggestions
                    </h4>
                    <ul className="space-y-2 text-sm leading-6 text-slate-300">
                      {item.evaluation.improvement_suggestions.map(
                        (suggestion, i) => (
                          <li key={i}>• {suggestion}</li>
                        ),
                      )}
                    </ul>
                  </div>

                  <div className="rounded-xl border border-violet-500/20 bg-violet-500/5 p-4">
                    <h4 className="mb-2 font-semibold text-violet-300">
                      Overall Feedback
                    </h4>
                    <p className="text-sm leading-7 text-slate-300">
                      {item.evaluation.overall_feedback}
                    </p>
                  </div>
                </div>
              )}
            </div>
          ))}
        </section>
      )}
    </div>
  )
}
