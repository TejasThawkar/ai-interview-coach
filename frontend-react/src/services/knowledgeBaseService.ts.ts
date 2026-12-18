
import api from '../lib/api'

export interface KnowledgeBaseDocument {
  source: string
  chunks: number
}

export interface KnowledgeBaseDocumentListResponse {
  documents: KnowledgeBaseDocument[]
  total_documents: number
}

export interface KnowledgeBaseUploadResponse {
  source: string
  pages: number
  chunks: number
  status: string
}

export interface KnowledgeBaseSource {
  citation_id: string
  source: string
  page_number: number | null
  chunk_id: string
}

export interface AskKnowledgeBaseRequest {
  question: string
  top_k?: number
}

export interface AskKnowledgeBaseResponse {
  answer: string
  sources: KnowledgeBaseSource[]
  provider: string | null
  model: string | null
  fallback_used: boolean
  latency_seconds: number
}

export interface KnowledgeBaseDeleteResponse {
  source: string
  deleted_chunks: number
  message: string
}

export const getKnowledgeBaseDocuments = async (): Promise<KnowledgeBaseDocumentListResponse> => {
  const response = await api.get<KnowledgeBaseDocumentListResponse>(
    '/knowledge-base/documents'
  )
  return response.data
}

export const uploadKnowledgeBaseDocument = async (
  file: File
): Promise<KnowledgeBaseUploadResponse> => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await api.post<KnowledgeBaseUploadResponse>(
    '/knowledge-base/upload',
    formData,
    { timeout: 120000 }
  )
  return response.data
}

export const deleteKnowledgeBaseDocument = async (
  filename: string
): Promise<KnowledgeBaseDeleteResponse> => {
  const response = await api.delete<KnowledgeBaseDeleteResponse>(
    `/knowledge-base/documents/${encodeURIComponent(filename)}`
  )
  return response.data
}

export const askKnowledgeBase = async (
  payload: AskKnowledgeBaseRequest
): Promise<AskKnowledgeBaseResponse> => {
  const response = await api.post<AskKnowledgeBaseResponse>(
    '/knowledge-base/ask',
    payload,
    { timeout: 120000 }
  )
  return response.data
}
