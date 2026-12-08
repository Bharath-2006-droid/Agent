# Bharath's Bot: local RAG study assistant

Upload study material (PDF, DOCX or TXT) and ask questions about it. The language model runs on your own machine through Ollama.

**Status:** prototype for single-user, local use.

## Features

- Chat with streamed responses
- Document upload with text extraction, chunking and embeddings
- Retrieval of the 3 closest chunks from ChromaDB for each question
- Short per-chat history (kept in memory, lost on restart)

## How it works

```text
Upload:   file -> text extraction -> 1000-char chunks (200 overlap)
               -> all-MiniLM-L6-v2 embeddings -> ChromaDB

Question: question -> embedding -> top 3 chunks
                   -> prompt + chat history -> Qwen3 8B (Ollama) -> streamed answer
```

| Layer | Used |
|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI |
| Retrieval | ChromaDB, sentence-transformers, LangChain text splitter |
| Model | Qwen3 8B via Ollama |

## Run it

You need Python, Node.js and [Ollama](https://ollama.com).

```bash
ollama pull qwen3:8b
```

Backend (run from `backend/`):

```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend (in a second terminal):

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. The frontend calls `http://127.0.0.1:8000` unless `NEXT_PUBLIC_API_URL` is set.

## Tests

```bash
cd backend
pip install pytest httpx
pytest
```

The tests replace the embedding model and Ollama with stand-ins, so they check storage, upload handling and chat history, not answer quality.

## Known limitations

- No authentication. All uploaded documents are searched by every chat.
- Chat history is not saved to disk.
- Answers do not cite the page they came from.
- Scanned PDFs without a text layer are not supported.
- Retrieval quality has not been measured.
