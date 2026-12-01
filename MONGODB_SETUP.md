# MongoDB version of "Audit - Agentic AI" - Setup Guide

This project now saves everything in **MongoDB** (before, results lived only in memory and were lost
when the server restarted).

## What is stored where

| Collection (database `audit_ai`) | What it holds |
|---|---|
| `audits` | One small document per audit: status, progress, 6 agent steps, summary, findings, risk data, narrative, validation |
| `audit_transactions` | One document per transaction row (about 10,100 rows per audit). Kept separate because MongoDB allows only 16 MB per document and one audit's rows are much bigger |
| `audit_reports` | The generated Word report (.docx) |

Uploaded Excel files and temporary report files are deleted from disk after each audit, because the
results are already in MongoDB. The file name, size and SHA-256 are kept in the `audits` document.

## Files that were added or changed

- NEW `backend/app/db/mongo.py` - connection
- NEW `backend/app/db/audit_store.py` - every database read/write is in this one file
- NEW `check_mongo.py` - tests your connection
- CHANGED `backend/app/services/audit_service.py` - saves to MongoDB instead of an in-memory dictionary
- CHANGED `backend/app/main.py`, `api/audit.py`, `api/reports.py`, `api/health.py`, `core/config.py`
- CHANGED `requirements.txt` (added `pymongo`), `.env.example`, `frontend/.env`, and `frontend/src/App.tsx`

The Audit History page reads persisted records using `GET /api/audits?limit=10&skip=0` (newest first).
The response includes the total audit count, summary metrics, transaction count, and report availability
looked up from `audit_reports`. History actions carry the selected audit ID into results, findings,
transactions, and report downloads so an older audit cannot be replaced by the latest local audit ID.
Audit detail requests omit transaction rows by default; Transaction Explorer requests one page at a time
from `/api/audits/{id}/transactions?skip=0&limit=50`. Other routes include
`DELETE /api/audits/{id}` and `/api/health` (database status).

Empty values (NaN) are sent as `null` - FastAPI cannot send NaN and could return an error.

---

## Step 1 - Install (once)

1. **Python 3.11** (your old `.venv` used 3.11) - https://www.python.org/downloads/
2. **Node.js 20 or newer** - https://nodejs.org
3. **MongoDB Community Server** - https://www.mongodb.com/try/download/community
   - Choose "Install as a Windows Service" and keep the default port 27017.
   - Also tick **MongoDB Compass** (a free app to look inside your database).

## Step 2 - Prepare the folder

1. Unzip this zip into a **new folder**.
2. Copy your old `.env` file (it has `GEMINI_API_KEY`) into the new project folder, next to `app.py`.
   (The key is not inside this zip on purpose.)
3. Add these two lines to `.env` (they are the defaults, so this is optional for local use):
   ```
   MONGODB_URI="mongodb://localhost:27017"
   MONGODB_DB_NAME="audit_ai"
   ```

## Step 3 - Run the backend (VS Code terminal 1)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python check_mongo.py
python -m uvicorn backend.app.main:app --reload --port 8000
```

- If `activate` is blocked: run `Set-ExecutionPolicy -Scope Process Bypass` first, then try again.
- `check_mongo.py` must say `OK - connected`.
- Open http://localhost:8000/docs - you will see all API routes.
- Open http://localhost:8000/api/health - it must show `"database": "connected"`.

## Step 4 - Run the frontend (VS Code terminal 2)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173, upload `data\unseen_test_dataset.xlsx`, and wait for the 6 agent steps.

## Step 5 - Check that MongoDB really has the data

Open **MongoDB Compass** -> connect to `mongodb://localhost:27017` -> database `audit_ai`.
You should see `audits`, `audit_transactions` and `audit_reports`.
Now stop the backend (Ctrl+C), start it again, and open the dashboard - the old audit is still there.

---

## If something goes wrong

| Message | Meaning / fix |
|---|---|
| `Cannot connect to MongoDB` or `check_mongo.py` says FAILED | MongoDB is not running. Press Win+R, type `services.msc`, start **MongoDB Server**. Or check `MONGODB_URI` in `.env` |
| `ModuleNotFoundError: pymongo` | Virtual environment not active, or `pip install -r requirements.txt` was not run |
| `ModuleNotFoundError: backend` | Run uvicorn from the project root folder (the folder that contains `backend` and `agents`) |
| Frontend shows "Failed to fetch" | Backend not running, or `frontend/.env` port is not 8000. Restart `npm run dev` after changing `.env` |
| Report writer prints "GEMINI_API_KEY not configured" | `.env` was not copied. The app still works with an offline narrative |
| scikit-learn version warning | Safe to ignore |

---

## Prompts for the VS Code AI (Copilot Chat / agent mode)

**Prompt A - run and verify (use this first)**

```
This project ("Audit -Agentic AI") has a FastAPI backend in backend/app, a React + Vite frontend in
frontend/, and agents/ + engine/ folders. MongoDB support is already added in
backend/app/db/mongo.py, backend/app/db/audit_store.py and backend/app/services/audit_service.py.
Do NOT redesign anything. Please:
1. Read MONGODB_SETUP.md and those three files.
2. Create a virtual environment, install requirements.txt and run `python check_mongo.py`.
   If MongoDB is not reachable, tell me exactly what to start - do not change code.
3. Start the backend: python -m uvicorn backend.app.main:app --reload --port 8000
   and check http://localhost:8000/api/health shows database "connected".
4. Start the frontend (cd frontend; npm install; npm run dev), upload data/unseen_test_dataset.xlsx
   and tell me if all 6 agent steps finish and the Word report downloads.
5. If anything fails, show me the full error and fix only the smallest thing needed.
   MongoDB must stay the only database. Never print, change or commit my .env or API keys.
Explain every step in simple English.
```

**Prompt B - transaction loading (already implemented)**

```
The React app now requests audit details with include_transactions=false, and Transaction Explorer
loads 50 rows per page from the paginated transactions endpoint. Keep this behavior when modifying
frontend/src/App.tsx so 10,100-row datasets are never fetched just to show a history or results page.
Do not change the Python agents or the engine.
```

**Prompt C - Azure preparation (later)**

```
Prepare this project for deployment on Microsoft Azure without changing its behaviour:
- Backend (FastAPI) on Azure App Service for Linux, Python 3.11: add gunicorn with the uvicorn worker
  and give me the exact startup command. All settings come from environment variables
  (MONGODB_URI, MONGODB_DB_NAME, GEMINI_API_KEY, CORS_ORIGINS).
- Frontend (Vite) on Azure Static Web Apps: VITE_API_URL must point to the deployed backend URL.
- Database: a MongoDB-compatible service (Azure DocumentDB or MongoDB Atlas). Only change MONGODB_URI.
- Add a .dockerignore, and a short DEPLOY_AZURE.md with the exact portal / az CLI steps.
Never put secrets in files that are committed. Explain every step in simple English.
```

---

## Azure later (short plan)

1. **Database** - Azure DocumentDB (the new name of "Azure Cosmos DB for MongoDB vCore", MongoDB-compatible)
   or MongoDB Atlas on Azure. This code only uses normal MongoDB operations, so you only change `MONGODB_URI`.
2. **Backend** - Azure App Service (Linux, Python 3.11). Set `MONGODB_URI`, `MONGODB_DB_NAME`,
   `GEMINI_API_KEY` and `CORS_ORIGINS` (your frontend URL) as *Application settings*. Do not upload `.env`.
3. **Frontend** - Azure Static Web Apps: set `VITE_API_URL` to the backend URL, run `npm run build`, deploy `dist`.
4. The frontend already pages transaction rows so history and results do not download the full dataset.
5. Keep one backend instance at the start: audits run in a background thread inside the web server.
   Their data is safe in MongoDB, but a restart during a run marks that audit as failed, and you run it again.

Each audit stores about 50-60 MB of transaction rows. If you use a small free database (Atlas free = 512 MB),
delete old audits with `DELETE /api/audits/{audit_id}`.
