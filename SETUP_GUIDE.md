# Inbox Sentinel Setup Guide

This guide is written for beginners. It walks you through running the project locally, step by step.

## 1. What you need

- Python 3.11+ installed
- Docker installed
- A Google account (Gmail)
- An OpenAI API key
- An ntfy app or account (https://ntfy.sh)

## 2. Install dependencies

```powershell
cd c:\email_system\inbox_sentinel
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Why:** This creates an isolated virtual environment, upgrades pip, and installs the required libraries.

## 3. Create the .env file

```powershell
copy .env.example .env
```

Then open `.env` and fill in the values:

- `DATABASE_URL` → if you are using Docker, the default is fine
- `QDRANT_URL` → default `http://localhost:6333`
- `OPENAI_API_KEY` → your OpenAI API key
- `GMAIL_CLIENT_ID` and `GMAIL_CLIENT_SECRET` → from Google Cloud Console
- `GMAIL_REDIRECT_URI` → `http://localhost:8000/auth/callback`
- `NTFY_TOPIC` → any unique name, e.g. `inbox-sentinel-123`
- `NTFY_SERVER_URL` → `https://ntfy.sh`

**Note:** Keeping secrets in `.env` is safe because `.gitignore` excludes it from version control.

## 4. Start the Docker services

```bash
docker-compose up -d
```

**Why:** This starts the PostgreSQL and Qdrant servers in the background.

## 5. Set up Google credentials

1. Place `credentials.json` in the `credentials/` folder.
2. If you do not have this file yet, follow `GMAIL_SETUP_GUIDE.md`.

## 6. Create the database tables

```bash
python -c "from src.database import init_db; init_db()"
```

**Why:** This creates the required tables in PostgreSQL.

## 7. Run the application

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Then open in your browser:

- `http://localhost:8000/health`
- `http://localhost:8000/pending-action-items`
- `http://localhost:8000/applications`

## 8. First run

The first time the app accesses Gmail, a browser window opens asking you to click `Allow`. The token is then saved to `credentials/token.pickle`.

## 9. Test notifications

You can use your `NTFY_TOPIC` to receive a notification on your phone.

```bash
curl -d "Test notification" https://ntfy.sh/<your_topic>
```

## 10. Run the tests (optional)

```bash
pytest
```

## 11. If something fails

- Docker won't start → check `docker ps`
- OpenAI key missing → check `.env`
- `credentials.json not found` → put the file in the correct folder
- Gmail auth blocked → click `Allow` in the browser

## 12. Important notes

- The system runs fully locally.
- The Gmail scope is read-only.
- If Qdrant retrieval fails, the system degrades gracefully instead of crashing.
- The notifier function is pluggable, so Telegram or another channel can be used in the future.
