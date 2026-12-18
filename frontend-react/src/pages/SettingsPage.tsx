
import { useCallback, useEffect, useState } from 'react'

import { motion } from 'framer-motion'
import {
  Activity,
  Bot,
  BrainCircuit,
  CheckCircle2,
  CircleAlert,
  Cpu,
  Database,
  RefreshCw,
  Server,
  Settings2,
  ShieldCheck,
  Wifi,
  WifiOff,
} from 'lucide-react'
import {
  getApplicationSettings,
  type ApplicationSettings,
} from '../services/settingsService'

const cardClass =
  'rounded-2xl border border-slate-700/60 bg-slate-900/70 p-5 md:p-6'

const labelClass =
  'text-xs font-medium uppercase tracking-wider text-slate-400'

const valueClass =
  'mt-2 text-sm font-semibold text-white break-all'

const domains = [
  'Java Backend Developer',
  'GenAI / AI Engineer',
  'Python Developer',
  'Full Stack Developer',
]

const experienceLevels = [
  'Fresher',
  '0-2 years',
  '2-4 years',
  '4-6 years',
  '6+ years',
]

function StatusIndicator({
  connected,
  label,
}: {
  connected: boolean
  label: string
}) {
  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-xs font-semibold ${
        connected
          ? 'bg-emerald-500/10 text-emerald-400'
          : 'bg-red-500/10 text-red-400'
      }`}
    >
      {connected ? (
        <CheckCircle2 size={14} />
      ) : (
        <CircleAlert size={14} />
      )}
      {label}
    </span>
  )
}

function InfoCard({
  icon: Icon,
  title,
  description,
  children,
}: {
  icon: typeof Server
  title: string
  description: string
  children: React.ReactNode
}) {
  return (
    <section className={cardClass}>
      <div className="mb-5 flex items-start gap-3">
        <div className="rounded-xl bg-violet-500/10 p-2.5 text-violet-400">
          <Icon size={21} />
        </div>
        <div>
          <h2 className="font-semibold text-white">{title}</h2>
          <p className="mt-1 text-xs text-slate-400">{description}</p>
        </div>
      </div>
      {children}
    </section>
  )
}

export default function SettingsPage() {
  const [settings, setSettings] = useState<ApplicationSettings | null>(null)
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [lastChecked, setLastChecked] = useState<Date | null>(null)
  const [apiConnected, setApiConnected] = useState(false)

  const loadSettings = useCallback(async (manual = false) => {
    if (manual) setRefreshing(true)
    else setLoading(true)

    setError(null)

    try {
      const data = await getApplicationSettings()
      setSettings(data)
      setApiConnected(true)
      setLastChecked(new Date())
    } catch (err) {
      console.error('Failed to load application settings:', err)
      setApiConnected(false)
      setError('Unable to load settings. Check whether the backend is running.')
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }, [])

  useEffect(() => {
    void loadSettings()
  }, [loadSettings])

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="text-center">
          <RefreshCw className="mx-auto animate-spin text-violet-400" size={28} />
          <p className="mt-3 text-sm text-slate-400">
            Loading application settings...
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-7 pb-10">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <div className="mb-2 flex items-center gap-2 text-violet-400">
            <Settings2 size={19} />
            <span className="text-xs font-semibold uppercase tracking-widest">
              Configuration
            </span>
          </div>
          <h1 className="text-3xl font-bold text-white">Settings</h1>
          <p className="mt-2 text-sm text-slate-400">
            Application information, AI providers and system status.
          </p>
        </div>

        <button
          onClick={() => void loadSettings(true)}
          disabled={refreshing}
          className="inline-flex items-center justify-center gap-2 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2.5 text-sm font-medium text-slate-200 transition hover:border-violet-500 disabled:opacity-50"
        >
          <RefreshCw
            size={16}
            className={refreshing ? 'animate-spin' : ''}
          />
          Refresh status
        </button>
      </div>

      {error && (
        <div className="flex items-center gap-3 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          <CircleAlert size={19} />
          {error}
        </div>
      )}

      {settings && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className={cardClass}
            >
              <div className="flex items-center justify-between">
                <span className={labelClass}>Backend API</span>
                <Server size={20} className="text-violet-400" />
              </div>
              <div className="mt-4">
                <StatusIndicator
                  connected={apiConnected}
                  label={apiConnected ? 'Connected' : 'Disconnected'}
                />
              </div>
              <p className="mt-3 text-xs text-slate-500">
                FastAPI application health
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.05 }}
              className={cardClass}
            >
              <div className="flex items-center justify-between">
                <span className={labelClass}>AI Provider Mode</span>
                <BrainCircuit size={20} className="text-blue-400" />
              </div>
              <p className="mt-4 text-2xl font-bold capitalize text-white">
                {settings.ai.provider}
              </p>
              <p className="mt-2 text-xs text-slate-500">
                Configured provider selection
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className={cardClass}
            >
              <div className="flex items-center justify-between">
                <span className={labelClass}>Application Version</span>
                <Activity size={20} className="text-emerald-400" />
              </div>
              <p className="mt-4 text-2xl font-bold text-white">
                v{settings.application.version}
              </p>
              <p className="mt-2 text-xs text-slate-500">
                {settings.application.name}
              </p>
            </motion.div>
          </div>

          <div className="grid gap-5 xl:grid-cols-2">
            <InfoCard
              icon={Bot}
              title="Gemini Configuration"
              description="Google Gemini model configuration"
            >
              <div className="space-y-4">
                <div>
                  <p className={labelClass}>Model</p>
                  <p className={valueClass}>
                    {settings.ai.gemini_model}
                  </p>
                </div>
                <div>
                  <p className={labelClass}>API Credentials</p>
                  <div className="mt-2">
                    <StatusIndicator
                      connected={settings.ai.gemini_configured}
                      label={
                        settings.ai.gemini_configured
                          ? 'API key configured'
                          : 'API key not configured'
                      }
                    />
                  </div>
                </div>
                <div className="rounded-xl border border-slate-700/60 bg-slate-950/60 p-3">
                  <div className="flex items-center gap-2 text-xs text-slate-400">
                    <ShieldCheck size={15} className="text-emerald-400" />
                    API credentials are never displayed in this interface.
                  </div>
                </div>
              </div>
            </InfoCard>

            <InfoCard
              icon={Cpu}
              title="Ollama Configuration"
              description="Local AI model and server configuration"
            >
              <div className="space-y-4">
                <div>
                  <p className={labelClass}>Model</p>
                  <p className={valueClass}>
                    {settings.ai.ollama_model}
                  </p>
                </div>
                <div>
                  <p className={labelClass}>Server URL</p>
                  <p className={valueClass}>
                    {settings.ai.ollama_base_url}
                  </p>
                </div>
                <div>
                  <p className={labelClass}>Connection</p>
                  <div className="mt-2">
                    <StatusIndicator
                      connected={settings.ai.ollama_connected}
                      label={
                        settings.ai.ollama_connected
                          ? 'Ollama connected'
                          : 'Ollama unavailable'
                      }
                    />
                  </div>
                </div>
              </div>
            </InfoCard>
          </div>

          <InfoCard
            icon={Database}
            title="Supported Interview Domains"
            description="Domains currently configured in the application"
          >
            <div className="grid gap-3 sm:grid-cols-2">
              {domains.map((domain) => (
                <div
                  key={domain}
                  className="flex items-center gap-3 rounded-xl border border-slate-700/60 bg-slate-950/50 p-3"
                >
                  <CheckCircle2 size={17} className="shrink-0 text-emerald-400" />
                  <span className="text-sm text-slate-200">{domain}</span>
                </div>
              ))}
            </div>
          </InfoCard>

          <InfoCard
            icon={BrainCircuit}
            title="Experience Levels"
            description="Available candidate experience categories"
          >
            <div className="flex flex-wrap gap-2">
              {experienceLevels.map((level) => (
                <span
                  key={level}
                  className="rounded-lg border border-slate-700 bg-slate-950/60 px-3 py-2 text-sm text-slate-300"
                >
                  {level}
                </span>
              ))}
            </div>
          </InfoCard>

          <div className={cardClass}>
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <Wifi size={17} className="text-violet-400" />
                  <h2 className="font-semibold text-white">
                    System Information
                  </h2>
                </div>
                <p className="mt-2 text-xs text-slate-400">
                  Last checked:{' '}
                  {lastChecked
                    ? lastChecked.toLocaleString()
                    : 'Not available'}
                </p>
              </div>
              <div className="flex items-center gap-2 text-xs text-slate-500">
                {settings.ai.ollama_connected ? (
                  <Wifi size={15} className="text-emerald-400" />
                ) : (
                  <WifiOff size={15} className="text-red-400" />
                )}
                Read-only configuration
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
