# Talk to a Folder

Talk to a Folder is a small Google Drive-based document assistant. A user connects Drive, pastes a folder link, indexes the supported files in that folder, and then asks questions against that content. Answers are grounded in retrieved document chunks and returned with citations.

I picked this project because it is close to the kind of systems I like building: document ingestion, retrieval, grounded LLM responses, and a simple interface around a very clear workflow.

## What it does

- Connects to Google Drive with a read-only token
- Accepts a Google Drive folder link
- Reads supported files from that folder
- Parses and chunks document content
- Builds a local index for that folder
- Answers questions using retrieved context from the indexed files
- Returns citations with snippets and Drive links when available

## Supported file types

For this MVP, I kept the file support intentionally narrow so the main flow stays reliable:

- Google Docs
- PDF
- TXT
- DOCX

## Tech stack

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS
- Axios

### Backend
- FastAPI
- Python
- OpenAI API
- Requests
- pdfplumber
- python-docx
- NumPy

## Project structure

```bash
backend/
  app/
    config.py
    main.py
    schemas.py
    services/
      google_drive.py
      parser.py
      chunker.py
      llm.py
      retriever.py
      index_store.py
  data/
    indexes/
frontend/
  src/
    components/
    lib/
    types/
```

## How it works

1. The frontend requests a Google Drive read-only access token.
2. The user pastes a Google Drive folder link.
3. The backend lists supported files in that folder.
4. Each file is downloaded or exported, parsed, and split into overlapping chunks.
5. The chunks are embedded and stored in a local JSON index for that folder.
6. When the user asks a question, the backend retrieves the most relevant chunks.
7. The LLM answers from that retrieved context and returns supporting citations.

## Before you run it

There are two things to know up front:

1. You need to add **your own OpenAI API key** in `backend/.env`. I did not include my key in the repo.
2. Google OAuth is currently set up in **testing mode**. I added my Gmail and Lillian's email as approved test users for local validation. If you want to sign in with a different Google account, you need to add that account as a test user in your Google Cloud project or move the app to production and complete the required verification.

## Setup

### 1) Prerequisites
Install these first:

- Node.js 18+
- Python 3.10+
- Git

You also need:

- a Google Cloud project
- an OpenAI API key

### 2) Google Cloud setup

1. Open Google Cloud Console.
2. Create a new project.
3. Enable the **Google Drive API**.
4. Configure the OAuth consent screen.
5. Create an **OAuth Client ID**.
6. Choose **Web application**.
7. Add this JavaScript origin:
   - `http://localhost:5173`
8. Copy the Google client ID.
9. Keep the app in **Testing** mode unless you want to handle production verification.
10. Add your Google account under **Test users** if you are testing locally.

This version uses the frontend Google token flow, so there is no backend OAuth callback route in the MVP.

### 3) Backend setup

Open a terminal inside the `backend` folder.

Create a virtual environment:

```bash
python -m venv venv
```

Activate it.

**Windows**
```bash
venv\Scripts\activate
```

**Mac/Linux**
```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file by copying `.env.example`.

**backend/.env**
```env
OPENAI_API_KEY=your_openai_api_key
FRONTEND_URL=http://localhost:5173
BACKEND_HOST=http://localhost:8000
MODEL_NAME=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

Quick checks:

```text
http://localhost:8000/health
http://localhost:8000/docs
```

### 4) Frontend setup

Open another terminal inside the `frontend` folder.

Install dependencies:

```bash
npm install
```

Create a `.env` file by copying `.env.example`.

**frontend/.env**
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_GOOGLE_CLIENT_ID=your_google_client_id
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### 5) Local test flow

After both apps are running:

1. Click **Connect Google Drive**
2. Approve Drive access
3. Paste a Google Drive folder link
4. Click **Index folder**
5. Wait for indexing to finish
6. Ask a question about the folder
7. Review the answer and citations

## Notes on implementation choices

A few deliberate choices I made in this version:

- I kept indexing synchronous so the main flow is easy to reason about and demo.
- I used a local JSON index instead of a database because the assignment is more about the document retrieval path than long-term persistence.
- I used chunk-level citations because sentence-level highlighting would take more file-type-specific parsing work.
- I limited support to a small set of reliable file types rather than claiming broad support without testing each parser path.
- Retrieval is dense-only in this version to keep the pipeline simple and easy to inspect.

## Good demo questions

- What are the biggest risks mentioned across these files?
- Summarize the action items across the folder.
- What decisions were made, and where are they documented?
- Are there any conflicting recommendations across the documents?

## Limitations

- No OCR for scanned PDFs
- No Google Sheets or Slides support yet
- No incremental sync yet
- No auth persistence across refreshes
- Citation granularity is chunk-level, not sentence-level
- Reviewers need to provide their own OpenAI API key to run the full indexing and question-answering flow

## Future improvements

If I were taking this further, I would add:

- background indexing jobs
- hybrid retrieval with reranking
- better source previews and highlighting
- incremental re-indexing when a folder changes
- support for additional Google Workspace file types
- per-user conversation history