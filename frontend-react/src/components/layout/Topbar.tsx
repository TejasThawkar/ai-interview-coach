
import { Bell, Search, Sun, Moon, ChevronDown } from 'lucide-react'
import { useLocation } from 'react-router-dom'
import { useTheme } from '../../contexts/ThemeContext'

const pageTitles: Record<string, string> = {
  '/': 'Dashboard',
  '/interview': 'Interview Setup',
  '/evaluations': 'Evaluations',
  '/history': 'Interview History',
  '/roadmap': 'Learning Roadmap',
  '/learning': 'Guided Learning',
  '/knowledge-base': 'Knowledge Base',
  '/settings': 'Settings',
}

export default function Topbar() {
  const location = useLocation()
  const { theme, toggleTheme } = useTheme()

  const pageTitle = pageTitles[location.pathname] ?? 'AI Interview Coach'

  return (
    <header className="flex h-[76px] items-center justify-between border-b border-slate-200 bg-white/90 px-5 backdrop-blur-xl dark:border-white/10 dark:bg-[#0B1020]/90 md:px-8">
      <div>
        <h2 className="text-lg font-bold text-slate-900 dark:text-white">
          {pageTitle}
        </h2>
        <p className="hidden text-xs text-slate-500 dark:text-slate-400 sm:block">
          Welcome back! Ready to improve your skills?
        </p>
      </div>

      <div className="flex items-center gap-2 md:gap-4">
        <div className="hidden items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 dark:border-white/10 dark:bg-white/5 md:flex">
          <Search size={17} className="text-slate-400" />
          <input
            type="text"
            placeholder="Search anything..."
            className="w-36 bg-transparent text-sm text-slate-800 outline-none placeholder:text-slate-400 dark:text-white lg:w-48"
          />
          <span className="rounded border border-slate-200 px-1.5 py-0.5 text-[10px] text-slate-400 dark:border-white/10">
            /
          </span>
        </div>

        <button
          onClick={toggleTheme}
          aria-label="Toggle theme"
          title={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
          className="rounded-xl border border-slate-200 p-2.5 text-slate-600 transition hover:bg-slate-100 dark:border-white/10 dark:text-slate-300 dark:hover:bg-white/10"
        >
          {theme === 'dark' ? <Sun size={18} /> : <Moon size={18} />}
        </button>

        <button
          aria-label="Notifications"
          className="relative rounded-xl border border-slate-200 p-2.5 text-slate-600 transition hover:bg-slate-100 dark:border-white/10 dark:text-slate-300 dark:hover:bg-white/10"
        >
          <Bell size={18} />
          <span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-violet-500 ring-2 ring-white dark:ring-[#0B1020]" />
        </button>

        <div className="hidden h-8 w-px bg-slate-200 dark:bg-white/10 sm:block" />

        <button className="flex items-center gap-2 rounded-xl p-1.5 transition hover:bg-slate-100 dark:hover:bg-white/5">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-violet-500 to-blue-600 text-xs font-bold text-white">
            TT
          </div>

          <div className="hidden text-left sm:block">
            <p className="text-xs font-semibold text-slate-900 dark:text-white">
              My Profile
            </p>
            <p className="text-[10px] text-slate-500 dark:text-slate-400">
              Software Engineer
            </p>
          </div>

          <ChevronDown
            size={15}
            className="hidden text-slate-400 sm:block"
          />
        </button>
      </div>
    </header>
  )
}
