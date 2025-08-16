# Answering Questions from PDF (RAG)

A PDF Q&A system that:

- Ingests a PDF, chunks it, embeds with Gemini embeddings (GoogleGenerativeAIEmbeddings), and stores vectors in Qdrant.
- Answers questions via Gemini chat API and persists Q&A into MySQL.
- Provides a Streamlit UI for upload and asking, plus a Flask app for chat history and HTML views.

## Features

- **Upload a PDF** and ask questions with context-aware answers.
- **Vector store**: Qdrant (Docker).
- **LLM**: Gemini via OpenAI-compatible client.
- **Persistent chat history** in MySQL, with a web page to browse it.
- **Streamlit apps**:
  - `streamlit_apps/home.py` (home/launch)
  - `streamlit_apps/Answer-question.py` (upload + ask)

## Repository Structure

- `app.py` — Flask app, starts Streamlit apps and exposes endpoints.
- `streamlit_apps/` — Streamlit UIs (`home.py`, `Answer-question.py`).
- `db/DB_services.py` — MySQL helpers (connect, insert, fetch).
- `docker/docker-compose.db.yml` — Qdrant service.
- `frontend/` — HTML templates for Flask (`home.html`, `Answer_question.html`).
- `static/images/` — assets (e.g., `System_design_pdf_rag.png`).
- `uploads/` — uploaded PDFs (local storage).
- `conf/.env` — environment variables (create this file).

## Demo Files

**Streamlit UI**

- `streamlit_apps/demp.py`
- `main.py`

**DB Files**

- `connect_MySQL_DB.py`

## Requirements

- Python 3.10+
- Docker (for Qdrant)
- MySQL (local or remote)
- Google AI Studio API key (Gemini)

Python packages used:

- Flask, streamlit
- requests, python-dotenv
- langchain_community, langchain_text_splitters, langchain_google_genai, langchain_qdrant
- openai
- mysql-connector-python

Note: `requirements.txt` currently includes a subset. If anything is missing, install it explicitly (see Setup).

## Setup

1. Create and activate a virtualenv

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies

```bash
pip install -r requirements.txt
# If needed (not in requirements.txt):
pip install streamlit requests mysql-connector-python qdrant-client
```

3. Start Qdrant (vector DB)

```bash
docker compose -f docker/docker-compose.db.yml up -d
# Exposes Qdrant at http://localhost:6333
```

4. Configure environment variables
   Create `conf/.env`:

```env
# MySQL
MYSQL_HOST=your_address
MYSQL_USER=your_user
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_database

# (Gemini key is entered in the Streamlit UI; not required here)
```

Ensure your MySQL server is running and the database defined in `MYSQL_DATABASE` exists.

5. Run the application

```bash
python app.py
```

- Flask: http://127.0.0.1:3000
- Streamlit auto-starts:
  - Home: http://localhost:8501
  - Answer-question: http://localhost:8502

## Usage

- Visit Streamlit Home (8501). From there open the Answer-question app or directly open http://localhost:8502.
- In `streamlit_apps/Answer-question.py` UI:
  - Enter your Gemini API key (link provided to generate one).
  - Upload a PDF.
  - Type a question and click “Submit”.
  - The answer appears below. The sidebar shows link buttons for chat history per PDF (table).
- Click a primary “📄” link button in the sidebar to open chat history in the Flask app at `/chat-history` for that PDF.

## Data Flow

- PDF is chunked with `RecursiveCharacterTextSplitter`.
- Embeddings via `GoogleGenerativeAIEmbeddings` using your API key.
- Chunks stored in Qdrant (collection name = file name without extension).
- Top-k similar chunks retrieved for a query; system prompt constructed.
- Chat completion via Gemini (`OpenAI` client with Gemini base_url).
- Q&A + system prompt saved in MySQL per file (table per PDF).

## API Endpoints (Flask)

- `POST /submit?table={TABLE_NAME}&PATH={file_path}&API={API}&QUESTION={question}`
  - Accepts multipart file upload (`files_meta_data`) or uses `PATH` query.
  - Returns JSON with `ANSWER`, `messages`, `TABLES` when `Accept: application/json` or `?format=json`.
  - Otherwise redirects to `/chat-history`.
- `GET /chat-history?table={TABLE_NAME}&PATH={file_path}&API={API}&QUESTION={question}`
  - Renders HTML history and shows source PDF if available.
- `GET /uploads/<filename>` — serves uploaded file.

## Ports

- Flask: 3000 (`app.py`)
- Streamlit Home: 8501 (`streamlit_apps/home.py`)
- Streamlit Answer-question: 8502 (`streamlit_apps/Answer-question.py`)
- Qdrant: 6333 (Docker)

## Troubleshooting

- **Qdrant 6333 not reachable**
  - Ensure Docker is running and `docker compose up -d` succeeded.
- **MySQL connection errors**
  - Verify `conf/.env` values and that the DB exists. Ensure network access.
- **Invalid API key / no answers**
  - Generate a valid Gemini key. Confirm the key is pasted in the Streamlit UI.
- **Port conflicts (3000, 8501, 8502)**
  - Stop other services or adjust ports in `app.py` and Streamlit launch.
- **Missing packages**
  - Install extras: `pip install streamlit requests mysql-connector-python`.

## Security Notes

- Never commit secrets. Keep `conf/.env` out of version control.
- Uploaded PDFs are stored under `uploads/` locally.

## Development

- Initialize git (if needed):

```bash
git init
```

- Recommended `.gitignore` entries:

```
conf/.env
venv
__pycache__
db/__pycache__
uploads/
```
