# Inbox Sentinel Setup Guide

Ye guide bilkul beginner ke liye hai. Aapko step-by-step bataya gaya hai kaise locally project chalana hai.

## 1. Aapko kya chahiye

- Python 3.11+ installed
- Docker installed
- Google account (Gmail)
- OpenAI API key
- ntfy app or account (https://ntfy.sh)

## 2. Project clone aur dependency install

```bash
cd c:\email_system\inbox_sentinel
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Kyun:** Ye commands python ka package manager update karte hain aur required libraries install karte hain.

## 3. .env file create karo

```bash
copy .env.example .env
```

Fir `.env` file open karo aur values bhar do:

- `DATABASE_URL` → agar aap docker use kar rahe hain to default theek hai
- `QDRANT_URL` → default `http://localhost:6333`
- `OPENAI_API_KEY` → apna OpenAI API key daalo
- `GMAIL_CLIENT_ID` aur `GMAIL_CLIENT_SECRET` → Google Cloud se milenge
- `GMAIL_REDIRECT_URI` → `http://localhost:8000/auth/callback`
- `NTFY_TOPIC` → koi unique name, jaise `inbox-sentinel-123`
- `NTFY_SERVER_URL` → `https://ntfy.sh`

**Note:** `.env` mein secrets rakhna safe hai kyunki `.gitignore` unhe ignore karta hai.

## 4. Docker services chalao

```bash
docker-compose up -d
```

**Kyun:** Ye command Postgres aur Qdrant server ko background mein start karega.

## 5. Google credentials setup

1. `credentials.json` ko `credentials/` folder mein daalo.
2. Agar ye file abhi tak nahi mili, to `GMAIL_SETUP_GUIDE.md` follow karo.

## 6. Database tables create karo

```bash
python -c "from src.database import init_db; init_db()"
```

**Kyun:** Ye command PostgreSQL mein required tables create karega.

## 7. Application chalana

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Fir browser mein kholo:

- `http://localhost:8000/health`
- `http://localhost:8000/pending-action-items`
- `http://localhost:8000/applications`

## 8. First run

Pehli baar Gmail access karne par browser popup aayega jahan aapko `Allow` click karna hai. Token `credentials/token.pickle` mein save ho jayega.

## 9. Notification test karo

Aap `NTFY_TOPIC` use karke phone par notification dekh sakte ho.

```bash
curl -d "Test notification" https://ntfy.sh/<your_topic>
```

## 10. Agar kuch fail hota hai

- `Docker` start nahi ho raha → `docker ps` check karo
- `OpenAI key` missing → `.env` check karo
- `credentials.json not found` → file sahi folder mein rakho
- `Gmail auth` blocked → browser mein allow karo

## 11. Important notes

- System fully local hai
- Gmail scope read-only hai
- Qdrant retrieval fail ho to bhi system crash nahi karega
- Notifier function pluggable hai, future mein Telegram bhi use ho sakta hai
