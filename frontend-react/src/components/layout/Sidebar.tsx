
import {
  LayoutDashboard,
  MessagesSquare,
  ClipboardCheck,
  History,
  Map,
  GraduationCap,
  BookOpen,
  Settings,
  BrainCircuit,
  PanelLeftClose,
  PanelLeftOpen,
} from 'lucide-react'
import { NavLink } from 'react-router-dom'
import { useState } from 'react'

const navigation = [
  {
    title: 'WORKSPACE',
    items: [
      { label: 'Dashboard', path: '/', icon: LayoutDashboard },
      { label: 'Interview Setup', path: '/interview', icon: MessagesSquare },
      { label: 'Evaluations', path: '/evaluations', icon: ClipboardCheck },
      { label: 'Interview History', path: '/history', icon: History },
    ],
  },
  {
    title: 'LEARNING',
    items: [
      { label: 'Learning Roadmap', path: '/roadmap', icon: Map },
      { label: 'Guided Learning', path: '/learning', icon: GraduationCap },
      { label: 'Knowledge Base', path: '/knowledge-base', icon: BookOpen },
    ],
  },
]

interface SidebarProps {
  onNavigate?: () => void
}

export default function Sidebar({ onNavigate }: SidebarProps) {
  const [collapsed, setCollapsed] = useState(false)

  return (
    <aside
      className={`flex h-screen flex-col border-r border-slate-200 bg-white transition-all duration-300 dark:border-white/10 dark:bg-[#0B1020] ${
        collapsed ? 'w-[76px]' : 'w-[260px]'
      }`}
    >
      <div className="flex h-[76px] items-center justify-between border-b border-slate-200 px-5 dark:border-white/10">
        <div className="flex items-center gap-3 overflow-hidden">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-violet-600 to-blue-600 text-white shadow-lg shadow-violet-500/20">
            <BrainCircuit size={23} />
          </div>

          {!collapsed && (
            <div className="whitespace-nowrap">
              <h1 className="text-sm font-bold tracking-wide text-slate-900 dark:text-white">
                AI Interview
              </h1>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                COACH PLATFORM
              </p>
            </div>
          )}
        </div>

        <button
          onClick={() => setCollapsed(!collapsed)}
          className="hidden rounded-lg p-2 text-slate-500 transition hover:bg-slate-100 hover:text-slate-900 dark:hover:bg-white/10 dark:hover:text-white lg:block"
          aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {collapsed ? (
            <PanelLeftOpen size={18} />
          ) : (
            <PanelLeftClose size={18} />
          )}
        </button>
      </div>

      <nav className="flex-1 space-y-7 overflow-y-auto px-3 py-6">
        {navigation.map((section) => (
          <div key={section.title}>
            {!collapsed && (
              <p className="mb-3 px-3 text-[10px] font-bold tracking-[0.16em] text-slate-400 dark:text-slate-500">
                {section.title}
              </p>
            )}

            <div className="space-y-1">
              {section.items.map((item) => {
                const Icon = item.icon

                return (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    end={item.path === '/'}
                    onClick={onNavigate}
                    title={collapsed ? item.label : undefined}
                    className={({ isActive }) =>
                      `group flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition-all ${
                        isActive
                          ? 'bg-violet-50 text-violet-700 dark:bg-violet-500/15 dark:text-violet-300'
                          : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-white/5 dark:hover:text-white'
                      } ${collapsed ? 'justify-center' : ''}`
                    }
                  >
                    <Icon size={19} className="shrink-0" />

                    {!collapsed && <span>{item.label}</span>}
                  </NavLink>
                )
              })}
            </div>
          </div>
        ))}
      </nav>

      <div className="border-t border-slate-200 p-3 dark:border-white/10">
        <NavLink
          to="/settings"
          onClick={onNavigate}
          title={collapsed ? 'Settings' : undefined}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${
              isActive
                ? 'bg-violet-50 text-violet-700 dark:bg-violet-500/15 dark:text-violet-300'
                : 'text-slate-600 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-white/5'
            } ${collapsed ? 'justify-center' : ''}`
          }
        >
          <Settings size={19} />
          {!collapsed && <span>Settings</span>}
        </NavLink>

        {!collapsed && (
          <div className="mt-4 rounded-xl border border-violet-200 bg-violet-50 p-3 dark:border-violet-500/20 dark:bg-violet-500/10">
            <p className="text-xs font-semibold text-violet-700 dark:text-violet-300">
              Keep improving!
            </p>
            <p className="mt-1 text-[11px] leading-relaxed text-slate-600 dark:text-slate-400">
              Practice consistently to improve your interview skills.
            </p>
          </div>
        )}
      </div>
    </aside>
  )
}
