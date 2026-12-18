
import api from '../lib/api'

export interface StartInterviewRequest {
  experience: string
  domain: string
}

export interface StartInterviewResponse {
  interview_id: string
  question: string
  status: string
}

export interface SubmitAnswerRequest {
  candidate_answer: string
}

export interface SubmitAnswerResponse {
  interview_id: string
  answer_id: string
  question: string
  candidate_answer: string
  next_question: string
  status: string
}

export interface ResumeInterviewResponse {
  interview_id: string
  domain: string
  experience: string
  current_question: string
  status: string
  message: string
}

export interface InterviewHistoryItem {
  answer_id: string
  question: string
  candidate_answer: string
  evaluation: {
    score: number
    technical_accuracy: number
    explanation_quality: number
    strengths: string[]
    weaknesses: string[]
    improvement_suggestions: string[]
    overall_feedback: string
  } | null
  coaching: {
    performance_summary: string
    topics_to_revise: string[]
    recommended_actions: string[]
    practice_questions: string[]
    preparation_priority: string
    motivational_feedback: string
  } | null
}

export interface InterviewHistoryResponse {
  interview_id: string
  domain: string
  experience: string
  status: string
  current_question: string
  answer_history: InterviewHistoryItem[]
}

export interface Interview {
  interview_id: string
  domain: string
  experience: string
  status: string
  created_at: string
  completed_at: string | null
}

export const startInterview = async (
  payload: StartInterviewRequest,
): Promise<StartInterviewResponse> => {
  const response = await api.post<StartInterviewResponse>(
    '/interviews/start',
    payload,
  )

  return response.data
}

export const getAllInterviews = async (): Promise<Interview[]> => {
  const response = await api.get<Interview[]>('/interviews/')
  return response.data
}

export const submitAnswer = async (
  interviewId: string,
  payload: SubmitAnswerRequest,
): Promise<SubmitAnswerResponse> => {
  const response = await api.post<SubmitAnswerResponse>(
    `/interviews/${interviewId}/answer`,
    payload,
  )

  return response.data
}

export const resumeInterview = async (
  interviewId: string,
): Promise<ResumeInterviewResponse> => {
  const response = await api.post<ResumeInterviewResponse>(
    `/interviews/${interviewId}/resume`,
  )

  return response.data
}

export const getInterviewHistory = async (
  interviewId: string,
): Promise<InterviewHistoryResponse> => {
  const response = await api.get<InterviewHistoryResponse>(
    `/interviews/${interviewId}/history`,
  )

  return response.data
}

export interface Evaluation {
  score: number
  technical_accuracy: number
  explanation_quality: number
  strengths: string[]
  weaknesses: string[]
  improvement_suggestions: string[]
  overall_feedback: string
}

export interface EvaluateAnswerResponse {
  interview_id: string
  answer_id: string
  provider: string
  model: string
  fallback_used: boolean
  latency_seconds: number
  evaluation: Evaluation
}

export const evaluateAnswer = async (
  interviewId: string,
  answerId: string,
): Promise<EvaluateAnswerResponse> => {
  const response = await api.post<EvaluateAnswerResponse>(
    `/interviews/${interviewId}/answers/${answerId}/evaluate`,
  )

  return response.data
}


export interface InterviewEvaluationSummary {
  interview_id: string
  total_questions: number
  evaluated_questions: number
  overall_score: number
  technical_accuracy: number
  explanation_quality: number
  strengths: string[]
  weaknesses: string[]
  improvement_suggestions: string[]
}

export const getInterviewEvaluationSummary = async (
  interviewId: string,
): Promise<InterviewEvaluationSummary> => {
  const response = await api.get<InterviewEvaluationSummary>(
    `/interviews/${interviewId}/evaluation-summary`,
  )

  return response.data
}
