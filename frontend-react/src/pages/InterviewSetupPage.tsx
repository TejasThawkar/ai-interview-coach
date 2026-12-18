
import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import { ArrowRight, BookOpen, BriefcaseBusiness, Loader2 } from 'lucide-react'
import { getDomains, getTopicsByDomain } from '../services/topicService'
import type { Topic } from '../services/topicService'
import { startInterview } from '../services/interviewService'
import { useNavigate } from 'react-router-dom'

export default function InterviewSetupPage() {
  const navigate = useNavigate()
  const [domains, setDomains] = useState<string[]>([])
  const [topics, setTopics] = useState<Topic[]>([])
  const [domain, setDomain] = useState('')
  const [experience, setExperience] = useState('2 years')
  const [selectedTopic, setSelectedTopic] = useState('')
  const [loading, setLoading] = useState(true)
  const [starting, setStarting] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadDomains = async () => {
      try {
        const result = await getDomains()
        setDomains(result)
        if (result.length > 0) setDomain(result[0])
      } catch {
        setError('Unable to load interview domains. Check your backend.')
      } finally {
        setLoading(false)
      }
    }

    void loadDomains()
  }, [])

  useEffect(() => {
    if (!domain) return

    const loadTopics = async () => {
      try {
        setSelectedTopic('')
        const result = await getTopicsByDomain(domain)
        setTopics(result.topics)
      } catch {
        setTopics([])
        setError('Unable to load topics for this domain.')
      }
    }

    void loadTopics()
  }, [domain])

  const handleStartInterview = async () => {
    if (!domain || !experience.trim()) {
      setError('Please select a domain and enter your experience.')
      return
    }

    try {
      setStarting(true)
      setError('')
      const result = await startInterview({ domain, experience })

        sessionStorage.setItem(
        `interview-question-${result.interview_id}`,
        result.question,
        )

        navigate(`/interview/${result.interview_id}`)
    } catch (err) {
      console.error('Failed to start interview:', err)
      setError('Unable to start interview. Please check the backend logs.')
    } finally {
      setStarting(false)
    }
  }

  if (loading) {
    return <div className="flex min-h-[60vh] items-center justify-center text-slate-400">
      <Loader2 className="mr-2 animate-spin" /> Loading interview setup...
    </div>
  }

  return (
    <div className="mx-auto max-w-6xl space-y-8 p-6 lg:p-8">
      <div>
        <p className="text-sm font-medium text-violet-400">INTERVIEW PREPARATION</p>
        <h1 className="mt-2 text-3xl font-bold text-slate-100 dark:text-white">
          Set up your interview
        </h1>
        <p className="mt-2 text-slate-400">
          Choose your role and experience to begin your AI-powered mock interview.
        </p>
      </div>

      {error && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400">
          {error}
        </div>
      )}

      <div className="grid items-start gap-6 lg:grid-cols-[1.1fr_0.9fr]">
        <motion.section
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-6 rounded-2xl border border-slate-700/60 bg-slate-900/70 p-6"
        >
          <div className="flex items-center gap-3">
            <BriefcaseBusiness className="text-violet-400" />
            <h2 className="text-lg font-semibold text-white">Your interview profile</h2>
          </div>

          <div>
            <label className="mb-2 block text-sm text-slate-300">Interview domain</label>
            <select
              value={domain}
              onChange={(event) => setDomain(event.target.value)}
              className="w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none focus:border-violet-500"
            >
              {domains.map((item) => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-2 block text-sm text-slate-300">Professional experience</label>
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

          <button
            onClick={handleStartInterview}
            disabled={starting || !domain}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3 font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {starting ? (
              <><Loader2 className="animate-spin" size={18} /> Starting...</>
            ) : (
              <>Start AI Interview <ArrowRight size={18} /></>
            )}
          </button>
        </motion.section>

        <motion.section
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="space-y-5 rounded-2xl border border-slate-700/60 bg-slate-900/70 p-6"
        >
          <div className="flex items-center gap-3">
            <BookOpen className="text-violet-400" />
            <h2 className="text-lg font-semibold text-white">Available topics</h2>
          </div>

          <p className="text-sm text-slate-400">
            Explore the topics available for your selected domain.
          </p>

          <div className="space-y-3">
            {topics.map((topic) => (
              <button
                key={topic.id}
                onClick={() => setSelectedTopic(
                  selectedTopic === topic.id ? '' : topic.id
                )}
                className={`w-full rounded-xl border p-4 text-left transition ${
                  selectedTopic === topic.id
                    ? 'border-violet-500 bg-violet-500/10'
                    : 'border-slate-700 bg-slate-950/60 hover:border-slate-500'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium text-white">{topic.name}</span>
                  <ArrowRight size={16} className="text-slate-500" />
                </div>
                <p className="mt-1 text-xs text-slate-400">{topic.category}</p>

                {selectedTopic === topic.id && (
                  <div className="mt-3 border-t border-slate-700 pt-3">
                    <p className="mb-2 text-xs font-medium text-violet-300">
                      {topic.difficulty}
                    </p>
                    <div className="flex flex-wrap gap-2">
                      {topic.subtopics.map((subtopic) => (
                        <span
                          key={subtopic}
                          className="rounded-md bg-slate-800 px-2 py-1 text-xs text-slate-300"
                        >
                          {subtopic}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </button>
            ))}
          </div>
        </motion.section>
      </div>
    </div>
  )
}
