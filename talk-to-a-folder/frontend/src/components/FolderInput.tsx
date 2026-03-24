import { useState } from 'react'

type Props = {
  onSubmit: (url: string) => void
  loading: boolean
}

export default function FolderInput({ onSubmit, loading }: Props) {
  const [folderUrl, setFolderUrl] = useState('')

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <label className="mb-2 block text-sm font-medium text-slate-700">Google Drive folder link</label>
      <input
        value={folderUrl}
        onChange={(e) => setFolderUrl(e.target.value)}
        placeholder="https://drive.google.com/drive/folders/..."
        className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm outline-none focus:border-slate-500"
      />
      <p className="mt-2 text-xs leading-5 text-slate-500">
        This MVP supports Google Docs, PDF, TXT, and DOCX files inside the folder.
      </p>
      <button
        onClick={() => onSubmit(folderUrl)}
        disabled={loading || !folderUrl.trim()}
        className="mt-3 rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {loading ? 'Indexing folder...' : 'Index folder'}
      </button>
    </div>
  )
}
