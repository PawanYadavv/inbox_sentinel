# Inbox Sentinel

Inbox Sentinel is a small prototype that turns unread Gmail messages into structured action items and mobile reminders. It demonstrates Gmail ingestion, AI-based classification, semantic context retrieval, and mobile push notifications.

## Quick overview
- Fetch unread Gmail messages (read-only OAuth)
- Classify emails and extract company, role, deadline, urgency
- Store emails and action items in PostgreSQL
- Store embeddings in Qdrant for semantic search
- Send mobile push via `ntfy` when an actionable deadline is detected

## Quickstart (local demo)

1. Copy the environment example and fill in your secrets (do NOT commit `.env`):
```bash
cp .env.example .env
# edit .env and add your OpenAI key, Gmail OAuth client, and ntfy topic
```

2. Start the backing services (PostgreSQL + Qdrant):
```bash
docker-compose up -d
```

3. Create a virtual environment, install dependencies, and start the server:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn src.main:app --host 127.0.0.1 --port 8000 --log-level info
```

4. Demo commands (in another terminal, with the venv activated):
```powershell
python -c "from src.scheduler import process_unread_emails; process_unread_emails()"
python -c "from src.scheduler import send_due_notifications; send_due_notifications()"
```

5. Useful URLs (open in browser):
 - Health: `http://127.0.0.1:8000/health`
 - Applications: `http://127.0.0.1:8000/applications`
 - Pending items: `http://127.0.0.1:8000/pending-action-items`
 - Ntfy topic (mobile/web): `https://ntfy.sh/<your_topic>`

## Files to review during demo
- `src/gmail_client.py` — Gmail OAuth and message parsing
- `src/classifier.py` — AI prompt, JSON extraction, deadline parsing
- `src/embeddings.py` / `src/qdrant_client.py` — embeddings and semantic retrieval
- `src/scheduler.py` — pipeline orchestration (fetch → classify → store → notify)
- `src/notifier.py` — `ntfy` integration
- `src/main.py` — FastAPI endpoints

## Security & publishing note
- Never commit `.env` or `credentials/credentials.json` to source control. These contain secrets used to access Gmail and OpenAI APIs.

## How to publish to GitHub (summary)
1. Create a new GitHub repository.
2. Initialize local git, add files, and ensure `.gitignore` contains `.env` and `credentials/`:
```bash
git init
git add .
git commit -m "Initial Inbox Sentinel prototype"
git remote add origin <your-git-url>
git branch -M main
git push -u origin main
```
3. Create a small `README.md` (this file), add a license (MIT or Apache-2.0), and publish a release if desired.

## Notes
- This is a prototype intended for demos. For production use you should rotate secrets, use a secrets manager, and add robust monitoring and retries.


