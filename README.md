# Spotify Architecture RAG App

A beginner-friendly Retrieval-Augmented Generation (RAG) app that answers questions
from `backend/spotify_web_app_architecture.pdf`.

## Project structure

```text
spotify_rag_app/
├── backend/
│   ├── backend-code.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── spotify_web_app_architecture.pdf
├── frontend/
│   ├── spotify.py
│   ├── requirements.txt
│   └── Dockerfile
├── .env
├── .gitignore
├── docker-compose.yml
└── README.md
```

## 1. Configure the API key

Copy `.env.example` to `.env`, then add your OpenAI API key:

```env
OPENAI_API_KEY=your_real_api_key
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

Never commit `.env` to GitHub.

## 2. Run with Docker

Run these commands from the project root (the folder containing `docker-compose.yml`):

```bash
docker compose up --build
```

Open:
- Streamlit UI: http://localhost:8501
- FastAPI docs: http://localhost:8000/docs

The backend reads the PDF when it starts, splits it into chunks, creates embeddings,
and builds a FAISS vector store. The FAISS index is saved in `backend/faiss_index/`
inside the backend container.

Stop the containers with:

```bash
docker compose down
```

## 3. Run without Docker (Windows)

Open two terminals from the project root.

### Terminal 1 — backend

```powershell
cd backend
py -3.11 -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend-code:app --reload
```

### Terminal 2 — frontend

```powershell
cd frontend
py -3.11 -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

For local (non-Docker) use, the frontend already defaults to `http://127.0.0.1:8000/ask`.
No code change is needed. Then run:

```powershell
streamlit run spotify.py
```

Open http://localhost:8501.

## How the RAG flow works

1. **Data ingestion:** `PyPDFLoader` reads the architecture PDF.
2. **Text splitter:** `RecursiveCharacterTextSplitter` divides the PDF text into overlapping chunks.
3. **Embeddings:** `OpenAIEmbeddings` converts each chunk into a vector.
4. **Vector store:** FAISS stores the vectors and supports similarity search.
5. **Retrieval:** When a question arrives, FAISS returns the four most relevant chunks.
6. **Generation:** `ChatOpenAI` answers using only those retrieved chunks.

This is a learning/demo app. The backend rebuilds the FAISS index on each startup so
that it always reflects the PDF. This uses OpenAI embedding API calls at startup.
