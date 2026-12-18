
import api from '../lib/api'

export type WeekStatus =
  | 'not_started'
  | 'in_progress'
  | 'completed'

export interface GenerateRoadmapRequest {
  domain: string
  target_role: string
  experience: string
  duration_weeks: number
  weekly_hours: number
}

export interface RoadmapWeek {
  week_id: string
  week_number: number
  title: string
  goal: string
  topics: string[]
  learning_activities: string[]
  practice_tasks: string[]
  checkpoint: string
  status: WeekStatus
}

export interface RoadmapResponse {
  roadmap_id: string
  domain: string
  target_role: string
  experience: string
  duration_weeks: number
  weekly_hours: number
  version: number
  status: string
  created_at: string
  weeks: RoadmapWeek[]
}

export interface RoadmapVersion {
  roadmap_id: string
  version: number
  created_at: string
  status: string
}

export interface RoadmapListItem {
  roadmap_id: string
  domain: string
  target_role: string
  experience: string
  duration_weeks: number
  weekly_hours: number
  version: number
  status: string
  created_at: string
}

export interface UpdateWeekStatusResponse {
  roadmap_id: string
  week_number: number
  status: WeekStatus
  message: string
}

export const generateRoadmap = async (
  payload: GenerateRoadmapRequest
): Promise<RoadmapResponse> => {
  const response = await api.post<RoadmapResponse>(
    '/roadmaps/generate',
    payload,
    {
      timeout: 120000, // 120 seconds
    }
  )

  return response.data
}

export const getRoadmap = async (
  roadmapId: string
): Promise<RoadmapResponse> => {
  const response = await api.get<RoadmapResponse>(
    `/roadmaps/${roadmapId}`
  )
  return response.data
}

export const getAllRoadmaps = async (): Promise<RoadmapListItem[]> => {
  const response = await api.get<RoadmapListItem[]>('/roadmaps')
  return response.data
}

export const getRoadmapVersions = async (
  domain: string,
  targetRole: string
): Promise<RoadmapVersion[]> => {
  const response = await api.get<RoadmapVersion[]>(
    '/roadmaps/versions',
    {
      params: {
        domain,
        target_role: targetRole,
      },
    }
  )
  return response.data
}

export const updateWeekStatus = async (
  roadmapId: string,
  weekNumber: number,
  status: WeekStatus
): Promise<UpdateWeekStatusResponse> => {
  const response = await api.patch<UpdateWeekStatusResponse>(
    `/roadmaps/${roadmapId}/weeks/${weekNumber}/status`,
    { status }
  )
  return response.data
}
