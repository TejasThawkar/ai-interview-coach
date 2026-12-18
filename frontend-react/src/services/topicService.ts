
import api from '../lib/api'

export interface Topic {
  id: string
  name: string
  category: string
  subtopics: string[]
  difficulty: string
}

export interface TopicsResponse {
  domain: string
  total_topics: number
  topics: Topic[]
}

export interface DomainsResponse {
  domains: string[]
}

export const getDomains = async (): Promise<string[]> => {
  const response = await api.get<DomainsResponse>('/topics/domains')
  return response.data.domains
}

export const getTopicsByDomain = async (
  domain: string,
): Promise<TopicsResponse> => {
  const response = await api.get<TopicsResponse>(
    `/topics/${encodeURIComponent(domain)}`,
  )
  return response.data
}
