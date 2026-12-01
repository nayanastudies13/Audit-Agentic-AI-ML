# Audit Agentic AI

An agentic AI audit application with a React frontend, FastAPI backend, and MongoDB persistence. It accepts audit spreadsheets, analyzes transactions, and provides findings and downloadable reports.

## Requirements

- Python 3.11
- Node.js 20 or newer
- MongoDB running locally on port 27017

## Run locally

1. Copy `.env.example` to `.env` and set your local configuration and API key there. Never commit `.env`.
2. In the project root, create and activate a Python environment, then install dependencies:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Start the backend:

   ```powershell
   python -m uvicorn backend.app.main:app --reload --port 8000
   ```

4. In another terminal, start the frontend:

   ```powershell
   cd frontend
   npm install
   npm run dev
   ```

5. Open <http://localhost:5173> and upload an audit spreadsheet.

See [MONGODB_SETUP.md](MONGODB_SETUP.md) for MongoDB setup and troubleshooting details. Local spreadsheets and generated reports are intentionally excluded from this public repository.
