import { useCallback, useEffect, useRef, useState } from 'react'
import { motion } from 'framer-motion'
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  FileText,
  FileUp,
  Files,
  Loader2,
  MessageSquare,
  Send,
  Sparkles,
  Trash2,
  UploadCloud,
  X,
} from 'lucide-react'
import {
  askKnowledgeBase,
  deleteKnowledgeBaseDocument,
  getKnowledgeBaseDocuments,
  uploadKnowledgeBaseDocument,
  type AskKnowledgeBaseResponse,
  type KnowledgeBaseDocument,
} from '../services/knowledgeBaseService.ts'

const cardClass = 'rounded-2xl border border-slate-700/60 bg-slate-900/70 p-5 sm:p-6'
const inputClass =
  'w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-500 focus:border-violet-500'

type ChatMessage = {
  id: string
  role: 'user' | 'assistant'
  content: string
  result?: AskKnowledgeBaseResponse
}

const formatBytes = (bytes: number) => {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

const getFileExtension = (filename: string) =>
  filename.split('.').pop()?.toUpperCase() ?? 'FILE'

export default function KnowledgeBasePage() {
  const fileInputRef = useRef<HTMLInputElement>(null)
  const [documents, setDocuments] = useState<KnowledgeBaseDocument[]>([])
  const [totalDocuments, setTotalDocuments] = useState(0)
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [question, setQuestion] = useState('')
  const [topK, setTopK] = useState(3)
  const [loadingDocuments, setLoadingDocuments] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [asking, setAsking] = useState(false)
  const [deletingFile, setDeletingFile] = useState<string | null>(null)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const loadDocuments = useCallback(async () => {
    try {
      setLoadingDocuments(true)
      const result = await getKnowledgeBaseDocuments()
      setDocuments(result.documents ?? [])
      setTotalDocuments(result.total_documents ?? result.documents?.length ?? 0)
      setError('')
    } catch (err) {
      console.error('Failed to load knowledge base documents:', err)
      setError('Unable to load your documents. Check that the backend is running and try again.')
    } finally {
      setLoadingDocuments(false)
    }
  }, [])

  useEffect(() => {
    void loadDocuments()
  }, [loadDocuments])

  const handleSelectFiles = (files: FileList | null) => {
    if (!files) return
    const incoming = Array.from(files)
    const allowedExtensions = ['pdf', 'txt', 'md']
    const valid = incoming.filter((file) => {
      const extension = file.name.split('.').pop()?.toLowerCase()
      return allowedExtensions.includes(extension ?? '') && file.size <= 10 * 1024 * 1024
    })
    if (valid.length !== incoming.length) {
      setError('Only PDF, TXT and Markdown files up to 10 MB each are supported.')
    } else {
      setError('')
    }
    setSelectedFiles((current) => {
      const combined = [...current]
      valid.forEach((file) => {
        if (!combined.some((item) => item.name === file.name && item.size === file.size)) {
          combined.push(file)
        }
      })
      return combined
    })
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  const handleUpload = async () => {
    if (selectedFiles.length === 0) {
      setError('Choose at least one document to upload.')
      return
    }
    setUploading(true)
    setError('')
    setNotice('')
    const uploaded: string[] = []
    const failed: string[] = []
    try {
      for (const file of selectedFiles) {
        try {
          const result = await uploadKnowledgeBaseDocument(file)
          uploaded.push(`${result.source} (${result.chunks} chunks)`)
        } catch (err) {
          console.error(`Failed to upload ${file.name}:`, err)
          failed.push(file.name)
        }
      }
      setSelectedFiles([])
      await loadDocuments()
      if (uploaded.length > 0) {
        setNotice(`Successfully indexed ${uploaded.length} document${uploaded.length === 1 ? '' : 's'}.`)
      }
      if (failed.length > 0) {
        setError(`Could not upload: ${failed.join(', ')}. Check for duplicate filenames or unsupported content.`)
      }
    } finally {
      setUploading(false)
    }
  }

  const handleDelete = async (filename: string) => {
    const confirmed = window.confirm(`Delete "${filename}" from your Knowledge Base?`)
    if (!confirmed) return
    try {
      setDeletingFile(filename)
      setError('')
      setNotice('')
      const result = await deleteKnowledgeBaseDocument(filename)
      setNotice(`${result.message} Removed ${result.deleted_chunks} indexed chunks.`)
      await loadDocuments()
    } catch (err) {
      console.error('Failed to delete document:', err)
      setError(`Unable to delete "${filename}". Please try again.`)
    } finally {
      setDeletingFile(null)
    }
  }

  const handleAsk = async (event?: React.FormEvent<HTMLFormElement>) => {
    event?.preventDefault()
    const trimmedQuestion = question.trim()
    if (!trimmedQuestion || asking) return
    if (documents.length === 0) {
      setError('Upload and index at least one document before asking a question.')
      return
    }
    const userMessage: ChatMessage = {
      id: `${Date.now()}-user`,
      role: 'user',
      content: trimmedQuestion,
    }
    setMessages((current) => [...current, userMessage])
    setQuestion('')
    setAsking(true)
    setError('')
    try {
      const result = await askKnowledgeBase({ question: trimmedQuestion, top_k: topK })
      setMessages((current) => [
        ...current,
        {
          id: `${Date.now()}-assistant`,
          role: 'assistant',
          content: result.answer,
          result,
        },
      ])
    } catch (err) {
      console.error('Knowledge Base question failed:', err)
      setError('Unable to generate an answer. Please check your AI provider and try again.')
    } finally {
      setAsking(false)
    }
  }

  return (
    <div className="mx-auto max-w-7xl space-y-7">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-medium tracking-wide text-violet-400">PERSONAL KNOWLEDGE</p>
          <h1 className="mt-2 text-3xl font-bold text-slate-100">Knowledge Base</h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-400">
            Upload your technical documents and ask questions. Your AI assistant retrieves relevant
            content and provides answers with source citations.
          </p>
        </div>
        <div className="flex items-center gap-2 self-start rounded-xl border border-violet-500/20 bg-violet-500/10 px-4 py-3 text-sm text-violet-200 sm:self-auto">
          <Sparkles size={17} />
          Retrieval-Augmented Generation
        </div>
      </div>

      {error && (
        <div className="flex items-start gap-2 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          <AlertCircle size={18} className="mt-0.5 shrink-0" />
          <span>{error}</span>
          <button onClick={() => setError('')} className="ml-auto text-red-200 hover:text-white" aria-label="Dismiss error">
            <X size={17} />
          </button>
        </div>
      )}
      {notice && (
        <div className="flex items-start gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm text-emerald-300">
          <CheckCircle2 size={18} className="mt-0.5 shrink-0" />
          <span>{notice}</span>
          <button onClick={() => setNotice('')} className="ml-auto text-emerald-200 hover:text-white" aria-label="Dismiss notice">
            <X size={17} />
          </button>
        </div>
      )}

      <div className="grid gap-5 sm:grid-cols-3">
        <div className={cardClass}>
          <div className="flex items-center justify-between">
            <p className="text-sm text-slate-400">Indexed Documents</p>
            <Files className="text-violet-400" size={20} />
          </div>
          <p className="mt-3 text-3xl font-bold text-white">{totalDocuments}</p>
        </div>
        <div className={cardClass}>
          <div className="flex items-center justify-between">
            <p className="text-sm text-slate-400">Total Indexed Chunks</p>
            <BookOpen className="text-blue-400" size={20} />
          </div>
          <p className="mt-3 text-3xl font-bold text-white">
            {documents.reduce((sum, document) => sum + document.chunks, 0)}
          </p>
        </div>
        <div className={cardClass}>
          <div className="flex items-center justify-between">
            <p className="text-sm text-slate-400">Supported Formats</p>
            <FileText className="text-emerald-400" size={20} />
          </div>
          <p className="mt-3 text-xl font-bold text-white">PDF · TXT · MD</p>
          <p className="mt-1 text-xs text-slate-500">Maximum 10 MB per file</p>
        </div>
      </div>

      <div className="grid items-start gap-6 xl:grid-cols-[0.85fr_1.15fr]">
        <div className="space-y-6">
          <motion.section
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            className={cardClass}
          >
            <div className="mb-5 flex items-center gap-3">
              <UploadCloud className="text-violet-400" size={22} />
              <div>
                <h2 className="font-semibold text-white">Upload Documents</h2>
                <p className="mt-1 text-xs text-slate-400">Add files to your personal knowledge library.</p>
              </div>
            </div>

            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              onDragOver={(event) => event.preventDefault()}
              onDrop={(event) => {
                event.preventDefault()
                handleSelectFiles(event.dataTransfer.files)
              }}
              className="flex w-full flex-col items-center justify-center rounded-xl border border-dashed border-slate-600 bg-slate-950/60 px-4 py-8 text-center transition hover:border-violet-500 hover:bg-violet-500/5"
            >
              <FileUp size={30} className="mb-3 text-violet-400" />
              <span className="text-sm font-semibold text-slate-200">Choose files or drag them here</span>
              <span className="mt-2 text-xs text-slate-500">PDF, TXT or Markdown · Up to 10 MB</span>
            </button>
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.txt,.md"
              multiple
              className="hidden"
              onChange={(event) => handleSelectFiles(event.target.files)}
            />

            {selectedFiles.length > 0 && (
              <div className="mt-4 space-y-2">
                {selectedFiles.map((file) => (
                  <div key={`${file.name}-${file.size}`} className="flex items-center gap-3 rounded-lg bg-slate-950/70 p-3">
                    <FileText size={18} className="shrink-0 text-violet-300" />
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm text-slate-200">{file.name}</p>
                      <p className="text-xs text-slate-500">{formatBytes(file.size)} · {getFileExtension(file.name)}</p>
                    </div>
                    <button
                      type="button"
                      onClick={() => setSelectedFiles((current) => current.filter((item) => item !== file))}
                      className="rounded-lg p-1 text-slate-400 hover:bg-slate-800 hover:text-white"
                      aria-label={`Remove ${file.name}`}
                    >
                      <X size={16} />
                    </button>
                  </div>
                ))}
                <button
                  type="button"
                  onClick={() => void handleUpload()}
                  disabled={uploading}
                  className="flex w-full items-center justify-center gap-2 rounded-xl bg-violet-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {uploading ? <Loader2 size={17} className="animate-spin" /> : <UploadCloud size={17} />}
                  {uploading ? 'Uploading and indexing...' : `Upload ${selectedFiles.length} document${selectedFiles.length === 1 ? '' : 's'}`}
                </button>
              </div>
            )}
          </motion.section>

          <section className={cardClass}>
            <div className="mb-5 flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <Files className="text-violet-400" size={21} />
                <div>
                  <h2 className="font-semibold text-white">Document Library</h2>
                  <p className="mt-1 text-xs text-slate-400">Your indexed documents and chunk counts.</p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => void loadDocuments()}
                disabled={loadingDocuments}
                className="rounded-lg border border-slate-700 px-3 py-2 text-xs font-medium text-slate-300 hover:bg-slate-800 disabled:opacity-50"
              >
                Refresh
              </button>
            </div>

            {loadingDocuments ? (
              <div className="flex items-center justify-center gap-2 py-8 text-sm text-slate-400">
                <Loader2 size={18} className="animate-spin" /> Loading documents...
              </div>
            ) : documents.length === 0 ? (
              <div className="rounded-xl border border-dashed border-slate-700 px-4 py-8 text-center">
                <Files size={28} className="mx-auto mb-3 text-slate-600" />
                <p className="text-sm font-medium text-slate-300">Your library is empty</p>
                <p className="mt-1 text-xs text-slate-500">Upload a document to start building your knowledge base.</p>
              </div>
            ) : (
              <div className="space-y-2">
                {documents.map((document) => (
                  <div key={document.source} className="flex items-center gap-3 rounded-xl border border-slate-800 bg-slate-950/50 p-3">
                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-violet-500/10 text-xs font-bold text-violet-300">
                      {getFileExtension(document.source)}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="break-all text-sm font-medium text-slate-200">{document.source}</p>
                      <p className="mt-1 text-xs text-slate-500">{document.chunks} indexed chunks</p>
                    </div>
                    <button
                      type="button"
                      onClick={() => void handleDelete(document.source)}
                      disabled={deletingFile === document.source}
                      className="rounded-lg p-2 text-slate-500 transition hover:bg-red-500/10 hover:text-red-300 disabled:opacity-50"
                      aria-label={`Delete ${document.source}`}
                      title="Delete document"
                    >
                      {deletingFile === document.source
                        ? <Loader2 size={17} className="animate-spin" />
                        : <Trash2 size={17} />}
                    </button>
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>

        <section className={`${cardClass} flex min-h-[620px] flex-col`}>
          <div className="mb-5 flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-5">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-500/15">
                <MessageSquare className="text-violet-300" size={21} />
              </div>
              <div>
                <h2 className="font-semibold text-white">Ask Your Knowledge Base</h2>
                <p className="mt-1 text-xs text-slate-400">Answers grounded in your uploaded documents.</p>
              </div>
            </div>
            <label className="flex items-center gap-2 text-xs text-slate-400">
              Retrieved sources
              <select
                value={topK}
                onChange={(event) => setTopK(Number(event.target.value))}
                className="rounded-lg border border-slate-700 bg-slate-950 px-2 py-1.5 text-sm text-slate-200 outline-none focus:border-violet-500"
              >
                {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((value) => (
                  <option key={value} value={value}>{value}</option>
                ))}
              </select>
            </label>
          </div>

          <div className="flex-1 space-y-4 overflow-y-auto pr-1">
            {messages.length === 0 && (
              <div className="flex min-h-[360px] flex-col items-center justify-center px-5 text-center">
                <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-violet-500/10">
                  <Sparkles size={27} className="text-violet-300" />
                </div>
                <h3 className="text-lg font-semibold text-white">What would you like to learn?</h3>
                <p className="mt-2 max-w-md text-sm leading-6 text-slate-400">
                  Ask questions about your uploaded notes, technical documentation, interview material,
                  or any indexed PDF, TXT and Markdown file.
                </p>
                <div className="mt-5 flex flex-wrap justify-center gap-2">
                  {['Summarize my documents', 'Explain the key concepts', 'Create interview questions'].map((suggestion) => (
                    <button
                      key={suggestion}
                      type="button"
                      onClick={() => setQuestion(suggestion)}
                      className="rounded-full border border-slate-700 px-3 py-2 text-xs text-slate-300 transition hover:border-violet-500 hover:text-violet-200"
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((message) => (
              <div key={message.id} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[95%] rounded-2xl p-4 sm:max-w-[90%] ${
                  message.role === 'user'
                    ? 'bg-violet-600 text-white'
                    : 'border border-slate-700 bg-slate-950/70 text-slate-200'
                }`}>
                  <p className="whitespace-pre-wrap text-sm leading-7">{message.content}</p>
                  {message.result && (
                    <div className="mt-4 border-t border-slate-700 pt-3">
                      <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-400">
                        {message.result.provider && <span>Provider: {message.result.provider}</span>}
                        {message.result.model && <span>Model: {message.result.model}</span>}
                        <span>{message.result.latency_seconds.toFixed(2)}s</span>
                        {message.result.fallback_used && <span className="text-amber-300">Fallback used</span>}
                      </div>
                      {message.result.sources.length > 0 && (
                        <div className="mt-4 space-y-2">
                          <p className="text-xs font-semibold uppercase tracking-wide text-violet-300">
                            Sources ({message.result.sources.length})
                          </p>
                          {message.result.sources.map((source) => (
                            <div key={source.citation_id} className="rounded-lg border border-slate-800 bg-slate-900/80 p-3">
                              <p className="break-all text-xs font-medium text-slate-200">
                                [{source.citation_id}] {source.source}
                              </p>
                              <p className="mt-1 text-xs text-slate-500">
                                {source.page_number !== null ? `Page ${source.page_number}` : 'Page not specified'}
                                {' · '}Chunk {source.chunk_id}
                              </p>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {asking && (
              <div className="flex justify-start">
                <div className="flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-950/70 px-4 py-3 text-sm text-slate-400">
                  <Loader2 size={16} className="animate-spin text-violet-400" />
                  Searching documents and generating an answer...
                </div>
              </div>
            )}
          </div>

          <form onSubmit={(event) => void handleAsk(event)} className="mt-5 border-t border-slate-800 pt-5">
            <label htmlFor="knowledge-question" className="mb-2 block text-xs font-medium text-slate-400">
              Your question
            </label>
            <div className="flex items-end gap-2">
              <textarea
                id="knowledge-question"
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' && !event.shiftKey) {
                    event.preventDefault()
                    void handleAsk()
                  }
                }}
                rows={2}
                maxLength={2000}
                placeholder="Ask something about your documents..."
                className={`${inputClass} min-h-[52px] resize-y`}
                disabled={asking}
              />
              <button
                type="submit"
                disabled={asking || !question.trim() || documents.length === 0}
                className="flex h-[52px] shrink-0 items-center justify-center gap-2 rounded-xl bg-violet-600 px-4 font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-40"
                aria-label="Send question"
              >
                {asking ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
              </button>
            </div>
            <p className="mt-2 text-xs text-slate-500">
              Press Enter to send · Shift + Enter for a new line · Maximum 2,000 characters
            </p>
          </form>
        </section>
      </div>
    </div>
  )
}
