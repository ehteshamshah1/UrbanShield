# UrbanShield deployment

## Architecture
- Frontend: React + Vite, deployed from `web/` to Vercel.
- API: FastAPI, deployed from `UrbanShield/` to Render.
- Data: SQLite database stored on a Render persistent disk at `/var/data/urbanshield.db`.
- Map: Leaflet + OpenStreetMap tiles. Map selection stores latitude and longitude with the incident.

## Deploy API
1. Create a Render Blueprint from this repository and use `render.yaml`.
2. The blueprint uses a paid Starter web service because persistent disks are not available on Render free web services.
3. After deployment, check `https://YOUR-API/api/health`.
4. For tighter browser security, set `CORS_ORIGINS` to the exact Vercel domain instead of `*`.

## Deploy frontend
1. Import the repository into Vercel.
2. Set Root Directory to `web`.
3. Set environment variable `VITE_API_URL` to the deployed Render API URL (no trailing slash).
4. Deploy. Vercel serves the React single-page app, including `/citizen`.

## Local development
API:
```powershell
cd UrbanShield
python -m pip install -r requirements.txt
python -m uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend:
```powershell
cd web
npm install
npm run dev
```
Create `web/.env.local` with `VITE_API_URL=http://localhost:8000` if needed.

## Important demo limitations
This repository is an academic simulation, not a live emergency service. Hospital/resource data and route estimates are illustrative. Do not enter real personal, medical or police case information. Public access, identity controls, evidence upload, rate limiting, monitoring, backups, and independent security review must be completed before any real operational use. Demo credentials must be replaced before public exposure.
