import { useState } from 'react'
import { ChatResponse } from '../types'

type Props = {
  disabled: boolean
  loading: boolean
  answer: ChatResponse | null
  onAsk: (question: string) => void
}

const sampleQuestions = [
  'What are the biggest risks mentioned across these files?',
  'Summarize the action items I should care about.',
  'What decisions were made, and where are they documented?',
]

export default function ChatWindow({ disabled, loading, answer, onAsk }: Props) {
  const [question, setQuestion] = useState('')

  const submit = () => {
    if (!question.trim()) return
    onAsk(question)
  }

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-1 text-sm font-semibold text-slate-800">Ask questions about this folder</div>
      <p className="mb-3 text-xs leading-5 text-slate-500">
        Answers are grounded in the indexed files below. If the documents do not support a claim, the assistant should say so.
      </p>
      <textarea
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        rows={4}
        placeholder="What are the key project risks mentioned across these files?"
        className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-slate-500"
      />

      <div className="mt-3 flex flex-wrap gap-2">
        {sampleQuestions.map((item) => (
          <button
            key={item}
            type="button"
            onClick={() => setQuestion(item)}
            className="rounded-full border border-slate-200 px-3 py-1 text-xs text-slate-600 hover:bg-slate-50"
          >
            {item}
          </button>
        ))}
      </div>

      <button
        onClick={submit}
        disabled={disabled || loading || !question.trim()}
        className="mt-3 rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {loading ? 'Generating answer...' : 'Generate answer'}
      </button>

      {answer && (
        <div className="mt-5 space-y-4">
          <div>
            <div className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-500">Answer</div>
            <div className="rounded-lg bg-slate-50 p-3 text-sm leading-6 text-slate-800">{answer.answer}</div>
          </div>

          <div>
            <div className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Top source chunks</div>
            <div className="space-y-3">
              {answer.citations.map((citation, idx) => (
                <div key={`${citation.file_id}-${idx}`} className="rounded-lg border border-slate-200 p-3">
                  <div className="flex items-center justify-between gap-3">
                    <div className="text-sm font-medium text-slate-900">{citation.file_name}</div>
                    <div className="text-xs text-slate-500">similarity {citation.score}</div>
                  </div>
                  <div className="mt-1 text-xs text-slate-500">Chunk {citation.chunk_index}</div>
                  <div className="mt-2 text-sm text-slate-700">{citation.snippet}</div>
                  {citation.web_view_link && (
                    <a
                      href={citation.web_view_link}
                      target="_blank"
                      rel="noreferrer"
                      className="mt-2 inline-block text-sm font-medium text-blue-600 hover:text-blue-800"
                    >
                      Open source file in Drive
                    </a>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
