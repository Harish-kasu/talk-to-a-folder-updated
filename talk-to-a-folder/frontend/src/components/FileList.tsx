import { FileSummary } from '../types'

type Props = {
  files: FileSummary[]
}

const statusClasses: Record<string, string> = {
  indexed: 'bg-emerald-100 text-emerald-700',
  skipped: 'bg-amber-100 text-amber-700',
  failed: 'bg-rose-100 text-rose-700',
}

export default function FileList({ files }: Props) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-3 text-sm font-semibold text-slate-800">Files reviewed</div>
      <div className="space-y-3">
        {files.map((file) => (
          <div key={file.file_id} className="rounded-lg border border-slate-200 p-3">
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="text-sm font-medium text-slate-900">{file.file_name}</div>
                <div className="mt-1 text-xs text-slate-500">{file.mime_type}</div>
              </div>
              <span
                className={`rounded-full px-2 py-1 text-xs font-medium ${statusClasses[file.status] || 'bg-slate-100 text-slate-700'}`}
              >
                {file.status}
              </span>
            </div>
            <div className="mt-2 text-xs text-slate-600">Chunks indexed: {file.chunk_count}</div>
            {file.note && <div className="mt-1 text-xs leading-5 text-slate-500">{file.note}</div>}
          </div>
        ))}
      </div>
    </div>
  )
}
