# Job Search Analysis - Freshers' Project
Complete project (frontend + backend + database config) ready to deploy.

## Structure
- frontend/      -> Vite + React + TypeScript + TailwindCSS
- backend/       -> Flask API (Python) using pandas + pymongo
- dataset/       -> sample_jobs.csv (example)
- logic/         -> ranking_logic.py (used by backend)
- deployment.md  -> deployment instructions (Render/Vercel/Railway)

## Quick start (local)
### Backend
1. Create a Python venv: `python -m venv venv && source venv/bin/activate`
2. `pip install -r backend/requirements.txt`
3. Set env var `MONGODB_URI` to your MongoDB connection string (or use local MongoDB).
   Example: export MONGODB_URI="mongodb://localhost:27017"
4. `cd backend && python app.py` (runs on http://127.0.0.1:5000)

### Frontend
1. `cd frontend`
2. `npm install`
3. `npm run dev` (Vite dev server, default http://localhost:5173)

## Notes
- The frontend uses the provided `index.html` and Tailwind theme (design.css).
- Dataset uploaded via frontend POSTs to `/upload` and is stored in MongoDB (collection: jobs).
- Search endpoint: `/search?skill=java&page=1&per_page=20`
- If no dataset is found, the API returns a JSON `{ "error": "No Database Found" }`.
- The dataset persists in the database until replaced manually.
