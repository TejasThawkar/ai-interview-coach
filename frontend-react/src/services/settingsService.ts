
import api from '../lib/api'

export interface ApplicationSettings {
  application: {
    name: string
    version: string
  }
  ai: {
    provider: 'auto' | 'gemini' | 'ollama'
    gemini_model: string
    gemini_configured: boolean
    ollama_model: string
    ollama_base_url: string
    ollama_connected: boolean
  }
}

export const getApplicationSettings = async (): Promise<ApplicationSettings> => {
  const response = await api.get<ApplicationSettings>('/settings')
  return response.data
}
