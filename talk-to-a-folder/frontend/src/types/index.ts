export type FileSummary = {
  file_id: string
  file_name: string
  mime_type: string
  web_view_link?: string | null
  status: string
  chunk_count: number
  note?: string | null
}

export type IngestResponse = {
  folder_id: string
  folder_name: string
  files_indexed: number
  chunks_indexed: number
  files_failed: number
  files: FileSummary[]
}

export type Citation = {
  file_id: string
  file_name: string
  web_view_link?: string | null
  snippet: string
  chunk_index: number
  score: number
}

export type ChatResponse = {
  answer: string
  citations: Citation[]
}
