import api from '../lib/api'

export type LearningStatus = 'not_started' | 'in_progress' | 'completed'

export interface StartLearningSessionRequest {
  roadmap_id: string
  week_id: string
  topic_id: string
  topic_name: string
}

export interface LearningSession {
  session_id: string
  roadmap_id: string
  week_id: string
  topic_id: string
  topic_name: string
  status: string
  created_at: string
}

export interface LearningPracticeQuestion {
  question: string
  hint: string
}

export interface LearningAttempt {
  attempt_id: string
  lesson_id: string
  question: string
  learner_answer: string
  score: number
  feedback: string
  strengths: string[]
  improvement_areas: string[]
  created_at: string
}

export interface LearningLesson {
  lesson_id: string
  lesson_number: number
  title: string
  objective: string
  explanation: string
  key_concepts: string[]
  examples: string[]
  key_takeaways: string[]
  practice_questions: LearningPracticeQuestion[]
  status: LearningStatus
  attempts?: LearningAttempt[]
}

export interface LearningSessionDetail extends LearningSession {
  completed_at?: string | null
  lessons: LearningLesson[]
}

export interface LearningProgress {
  roadmap_id: string
  week_id: string
  topic_id: string
  topic_name: string
  status: string
  lessons_completed: number
  total_lessons: number
  latest_score: number | null
}

export interface SubmitLearningAnswerRequest {
  question_index: number
  learner_answer: string
}

export const startLearningSession = async (
  payload: StartLearningSessionRequest
): Promise<LearningSession> => {
  const response = await api.post<LearningSession>(
    '/learning/sessions',
    payload
  )
  return response.data
}

export const generateLearningLessons = async (
  sessionId: string
): Promise<unknown> => {
  const response = await api.post(
    `/learning/sessions/${sessionId}/generate`,
    undefined,
    { timeout: 600000 }
  )
  return response.data
}

export const getLearningSession = async (
  sessionId: string
): Promise<LearningSessionDetail> => {
  const response = await api.get<LearningSessionDetail>(
    `/learning/sessions/${sessionId}`
  )
  return response.data
}

export const submitLearningAnswer = async (
  sessionId: string,
  lessonId: string,
  payload: SubmitLearningAnswerRequest
): Promise<unknown> => {
  const response = await api.post(
    `/learning/sessions/${sessionId}/lessons/${lessonId}/answers`,
    payload,
    { timeout: 600000 }
  )
  return response.data
}

export const updateLearningLessonStatus = async (
  lessonId: string,
  status: LearningStatus
): Promise<unknown> => {
  const response = await api.patch(
    `/learning/lessons/${lessonId}/status`,
    { status }
  )
  return response.data
}

export const completeLearningSession = async (
  sessionId: string
): Promise<unknown> => {
  const response = await api.post(
    `/learning/sessions/${sessionId}/complete`
  )
  return response.data
}

export const getLearningProgress = async (
  roadmapId: string,
  weekId: string,
  topicId: string
): Promise<LearningProgress> => {
  const response = await api.get<LearningProgress>('/learning/progress', {
    params: {
      roadmap_id: roadmapId,
      week_id: weekId,
      topic_id: topicId,
    },
  })
  return response.data
}
