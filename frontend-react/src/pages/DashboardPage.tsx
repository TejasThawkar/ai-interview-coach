
import {
  ArrowRight,
  BrainCircuit,
  BriefcaseBusiness,
  Clock3,
  Code2,
  Flame,
  GraduationCap,
  Play,
  Target,
  TrendingUp,
  Trophy,
  Zap,
} from 'lucide-react'
import { motion } from 'framer-motion'
import { useNavigate } from 'react-router-dom'

const stats = [
  {
    label: 'Interviews Completed',
    value: '24',
    change: '+4 this week',
    icon: BriefcaseBusiness,
    color: 'violet',
  },
  {
    label: 'Average Score',
    value: '82%',
    change: '+8% this month',
    icon: Target,
    color: 'blue',
  },
  {
    label: 'Practice Hours',
    value: '36.5',
    change: '+5.5 this week',
    icon: Clock3,
    color: 'emerald',
  },
  {
    label: 'Current Streak',
    value: '7 Days',
    change: 'Keep it going!',
    icon: Flame,
    color: 'orange',
  },
]

const quickActions = [
  {
    title: 'Mock Interview',
    description: 'Practice with your AI interviewer.',
    icon: BrainCircuit,
    color: 'violet',
  },
  {
    title: 'Coding Practice',
    description: 'Improve your problem-solving skills.',
    icon: Code2,
    color: 'blue',
  },
  {
    title: 'Guided Learning',
    description: 'Learn concepts step by step.',
    icon: GraduationCap,
    color: 'emerald',
  },
]

const recentSessions = [
  {
    title: 'Java Backend Developer',
    date: 'Today, 10:30 AM',
    score: '88%',
    status: 'Completed',
  },
  {
    title: 'Spring Boot & Microservices',
    date: 'Yesterday, 6:15 PM',
    score: '82%',
    status: 'Completed',
  },
  {
    title: 'GenAI Engineer',
    date: 'Dec 01, 2026',
    score: '76%',
    status: 'Completed',
  },
]

const colorStyles = {
  violet: {
    icon: 'bg-violet-500/10 text-violet-500 dark:text-violet-300',
    glow: 'from-violet-500/20 to-transparent',
  },
  blue: {
    icon: 'bg-blue-500/10 text-blue-500 dark:text-blue-300',
    glow: 'from-blue-500/20 to-transparent',
  },
  emerald: {
    icon: 'bg-emerald-500/10 text-emerald-500 dark:text-emerald-300',
    glow: 'from-emerald-500/20 to-transparent',
  },
  orange: {
    icon: 'bg-orange-500/10 text-orange-500 dark:text-orange-300',
    glow: 'from-orange-500/20 to-transparent',
  },
}

export default function DashboardPage() {
  const navigate = useNavigate()
  return (
    <div className="space-y-7 pb-8">
      {/* Welcome section */}
      <motion.section
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        className="relative overflow-hidden rounded-2xl border border-violet-500/20 bg-gradient-to-r from-violet-600 via-indigo-600 to-blue-600 p-6 text-white shadow-xl shadow-violet-950/10 md:p-8"
      >
        <div className="absolute -right-16 -top-24 h-72 w-72 rounded-full bg-white/10 blur-3xl" />

        <div className="relative z-10 max-w-2xl">
          <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-medium">
            <Zap size={14} />
            AI-powered interview preparation
          </div>

          <h1 className="text-2xl font-bold tracking-tight md:text-3xl">
            Welcome back!
          </h1>

          <p className="mt-3 max-w-xl text-sm leading-relaxed text-white/80 md:text-base">
            Every practice session brings you closer to your dream job.
            Let's make today count.
          </p>

            <button
            onClick={() => navigate('/interview')}
            className="mt-6 inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-semibold text-violet-700 shadow-lg transition hover:bg-violet-50"
            >
                <Play size={16} fill="currentColor" />
            Start an Interview
            <ArrowRight size={16} />
          </button>
        </div>

        <div className="absolute bottom-0 right-8 hidden opacity-20 md:block">
          <BrainCircuit size={190} strokeWidth={0.8} />
        </div>
      </motion.section>

      {/* Statistics */}
      <section>
        <div className="mb-4 flex items-center justify-between">
          <div>
            <h2 className="text-lg font-bold text-slate-900 dark:text-white">
              Your Progress
            </h2>
            <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
              Track your interview preparation journey
            </p>
          </div>
          <TrendingUp size={20} className="text-violet-500" />
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {stats.map((stat, index) => {
            const Icon = stat.icon
            const styles = colorStyles[stat.color as keyof typeof colorStyles]

            return (
              <motion.div
                key={stat.label}
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.08 }}
                className="relative overflow-hidden rounded-2xl border border-slate-200 bg-white p-5 dark:border-white/10 dark:bg-[#10182B]"
              >
                <div
                  className={`pointer-events-none absolute inset-0 bg-gradient-to-br ${styles.glow} opacity-40`}
                />

                <div className="relative flex items-start justify-between">
                  <div>
                    <p className="text-xs font-medium text-slate-500 dark:text-slate-400">
                      {stat.label}
                    </p>
                    <h3 className="mt-3 text-2xl font-bold text-slate-900 dark:text-white">
                      {stat.value}
                    </h3>
                    <p className="mt-2 text-xs text-emerald-500">
                      {stat.change}
                    </p>
                  </div>

                  <div className={`rounded-xl p-3 ${styles.icon}`}>
                    <Icon size={21} />
                  </div>
                </div>
              </motion.div>
            )
          })}
        </div>
      </section>

      {/* Quick actions */}
      <section>
        <h2 className="mb-4 text-lg font-bold text-slate-900 dark:text-white">
          Quick Actions
        </h2>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          {quickActions.map((action, index) => {
            const Icon = action.icon
            const styles = colorStyles[action.color as keyof typeof colorStyles]

            return (
              <motion.button
                key={action.title}
                onClick={() => {
                    if (action.title === 'Guided Learning') {
                    navigate('/learning')
                    } else {
                    navigate('/interview')
                    }
                }}
                initial={{ opacity: 0, y: 15 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="group flex items-center gap-4 rounded-2xl border border-slate-200 bg-white p-5 text-left transition hover:-translate-y-1 hover:border-violet-300 hover:shadow-lg dark:border-white/10 dark:bg-[#10182B] dark:hover:border-violet-500/40"
              >
                <div className={`rounded-xl p-3 ${styles.icon}`}>
                  <Icon size={23} />
                </div>

                <div className="min-w-0 flex-1">
                  <h3 className="text-sm font-semibold text-slate-900 dark:text-white">
                    {action.title}
                  </h3>
                  <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                    {action.description}
                  </p>
                </div>

                <ArrowRight
                  size={18}
                  className="shrink-0 text-slate-400 transition group-hover:translate-x-1 group-hover:text-violet-500"
                />
              </motion.button>
            )
          })}
        </div>
      </section>

      {/* Recent sessions and learning progress */}
      <section className="grid grid-cols-1 gap-5 xl:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-white/10 dark:bg-[#10182B] xl:col-span-2">
          <div className="mb-5 flex items-center justify-between">
            <div>
              <h2 className="font-bold text-slate-900 dark:text-white">
                Recent Interviews
              </h2>
              <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
                Your latest practice sessions
              </p>
            </div>
            <button
                onClick={() => navigate('/history')}
                className="text-xs font-semibold text-violet-500 hover:text-violet-400"
                >
                View all
                </button>
          </div>

          <div className="space-y-4">
            {recentSessions.map((session) => (
              <div
                key={session.title}
                className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4 last:border-0 last:pb-0 dark:border-white/5"
              >
                <div className="flex items-center gap-3">
                  <div className="rounded-xl bg-violet-500/10 p-3 text-violet-500">
                    <BriefcaseBusiness size={19} />
                  </div>
                  <div>
                    <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-200">
                      {session.title}
                    </h3>
                    <p className="mt-1 text-xs text-slate-500">
                      {session.date}
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-4">
                  <span className="rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-500">
                    {session.status}
                  </span>
                  <span className="text-sm font-bold text-slate-900 dark:text-white">
                    {session.score}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-white/10 dark:bg-[#10182B]">
          <div className="flex items-center gap-2">
            <Trophy size={19} className="text-amber-500" />
            <h2 className="font-bold text-slate-900 dark:text-white">
              Learning Progress
            </h2>
          </div>

          <p className="mt-2 text-xs text-slate-500 dark:text-slate-400">
            Your current learning roadmap
          </p>

          <div className="my-6 flex items-center justify-center">
            <div className="relative flex h-36 w-36 items-center justify-center rounded-full"
              style={{
                background: 'conic-gradient(#8b5cf6 0% 68%, #334155 68% 100%)',
              }}
            >
              <div className="flex h-28 w-28 flex-col items-center justify-center rounded-full bg-white dark:bg-[#10182B]">
                <span className="text-3xl font-bold text-slate-900 dark:text-white">
                  68%
                </span>
                <span className="text-xs text-slate-500">Completed</span>
              </div>
            </div>
          </div>

          <div className="space-y-4">
            <div>
              <div className="mb-2 flex justify-between text-xs">
                <span className="text-slate-600 dark:text-slate-300">
                  Java & Spring Boot
                </span>
                <span className="font-semibold text-slate-900 dark:text-white">
                  80%
                </span>
              </div>
              <div className="h-2 overflow-hidden rounded-full bg-slate-100 dark:bg-white/10">
                <div className="h-full w-[80%] rounded-full bg-violet-500" />
              </div>
            </div>

            <div>
              <div className="mb-2 flex justify-between text-xs">
                <span className="text-slate-600 dark:text-slate-300">
                  Python & GenAI
                </span>
                <span className="font-semibold text-slate-900 dark:text-white">
                  55%
                </span>
              </div>
              <div className="h-2 overflow-hidden rounded-full bg-slate-100 dark:bg-white/10">
                <div className="h-full w-[55%] rounded-full bg-blue-500" />
              </div>
            </div>
          </div>

          <button
        onClick={() => navigate('/roadmap')}
        className="mt-6 flex w-full items-center justify-center gap-2 rounded-xl border border-slate-200 py-3 text-xs font-semibold text-slate-700 transition hover:border-violet-400 hover:text-violet-500 dark:border-white/10 dark:text-slate-300"
        >
        Explore Roadmap
        <ArrowRight size={15} />
        </button>
        </div>
      </section>
    </div>
  )
}
