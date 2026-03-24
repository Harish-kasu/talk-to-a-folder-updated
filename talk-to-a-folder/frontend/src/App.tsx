import { useState } from 'react'
import api from './lib/api'
import GoogleLoginButton from './components/GoogleLoginButton'
import FolderInput from './components/FolderInput'
import FileList from './components/FileList'
import ChatWindow from './components/ChatWindow'
import { ChatResponse, IngestResponse } from './types'

export default function App() {
  const [accessToken, setAccessToken] = useState('')
  const [folderData, setFolderData] = useState<IngestResponse | null>(null)
  const [chatData, setChatData] = useState<ChatResponse | null>(null)
  const [ingestLoading, setIngestLoading] = useState(false)
  const [chatLoading, setChatLoading] = useState(false)
  const [error, setError] = useState('')

  const ingestFolder = async (folderUrl: string) => {
    if (!accessToken) {
      setError('Connect Google Drive before indexing a folder.')
      return
    }

    setError('')
    setIngestLoading(true)
    setChatData(null)

    try {
      const response = await api.post<IngestResponse>('/folders/ingest', {
        folder_url: folderUrl,
        access_token: accessToken,
      })
      setFolderData(response.data)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not index this folder. Please try again.')
    } finally {
      setIngestLoading(false)
    }
  }

  const askQuestion = async (question: string) => {
    if (!folderData?.folder_id) return
    setError('')
    setChatLoading(true)

    try {
      const response = await api.post<ChatResponse>('/chat/query', {
        folder_id: folderData.folder_id,
        question,
      })
      setChatData(response.data)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not generate an answer for that question.')
    } finally {
      setChatLoading(false)
    }
  }

  return (
    <div className="min-h-screen px-6 py-10">
      <div className="mx-auto max-w-6xl">
        <div className="mb-8 flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight text-slate-900">Talk to a Folder</h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
              Connect Google Drive, index a folder, and ask grounded questions across the files with citation-backed answers.
            </p>
          </div>
          <GoogleLoginButton onTokenReceived={setAccessToken} />
        </div>

        {accessToken && (
          <div className="mb-4 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-800">
            Drive access granted.
          </div>
        )}

        {error && (
          <div className="mb-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-800">
            {error}
          </div>
        )}

        <div className="grid gap-6 lg:grid-cols-[420px,1fr]">
          <div className="space-y-6">
            <FolderInput onSubmit={ingestFolder} loading={ingestLoading} />
            {folderData && (
              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="text-sm font-semibold text-slate-800">Indexed folder</div>
                <div className="mt-2 text-sm text-slate-700">{folderData.folder_name}</div>
                <div className="mt-1 text-xs text-slate-500">
                  {folderData.files_indexed} indexed · {folderData.files_failed} failed · {folderData.chunks_indexed} chunks
                </div>
              </div>
            )}
            {folderData && <FileList files={folderData.files} />}
          </div>

          <ChatWindow
            disabled={!folderData?.folder_id}
            loading={chatLoading}
            answer={chatData}
            onAsk={askQuestion}
          />
        </div>
      </div>
    </div>
  )
}
