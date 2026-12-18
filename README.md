# UrbanShield
**Map-based Urban Emergency & Disaster Response Management — Academic Demonstration**

UrbanShield is a browser-based React application backed by FastAPI. It demonstrates how Data Structures and Algorithms (DSA) and Database Systems concepts can support a simulated emergency response workflow.

## Main workspaces
- **Citizen Portal** — public incident intake, interactive OpenStreetMap pin selection, report tracking and hospital directory.
- **Operations Console** — incident review, verification, unit dispatch authorization, responder workflow and audit history.
- **DSA Laboratory** — priority heap, hash map lookup, BFS, DFS, Dijkstra shortest path and linked-list teaching visualization.
- **Database Explorer** — table/column browser and administrator-only read-only SQL console.

## Technology
- React + Vite + Leaflet for the browser interface.
- FastAPI + Python for API and DSA services.
- SQLite database, stored locally during development and on a persistent Render disk in the deployment blueprint.
- OpenStreetMap tiles for interactive map selection.

## Local run (Windows PowerShell)
Start the API in PowerShell window 1:
```powershell
cd UrbanShield
python -m pip install -r requirements.txt
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in PowerShell window 2:
```powershell
cd web
npm install
npm run dev
```
Open `http://localhost:5173` for staff login and `http://localhost:5173/citizen` for public citizen reporting.

Local academic demo credentials:
- Administrator: `admin / Shield@2026`
- Dispatcher: `dispatcher / Dispatch@2026`
- Responder: `responder / Rescue@2026`

## Database location
The local SQLite file is `UrbanShield/urbanshield.db`. It is created automatically on first API start. The Database Explorer provides schema inspection and read-only SQL queries for administrators. Never delete this file if you need to preserve local test data.

## DSA concepts demonstrated
- Binary heap / priority queue: rank incident handling by severity.
- Hash map: average O(1) lookup by incident reference.
- Graph: district adjacency representation.
- BFS / DFS: traverse the road-network graph.
- Dijkstra: weighted shortest illustrative route calculation.
- Linked list: model ordered incident activity nodes.
- Big-O analysis: explain operation costs and trade-offs.

## Public deployment
See [DEPLOYMENT.md](DEPLOYMENT.md). The included Render blueprint uses a persistent disk for SQLite; the disk-backed service is paid. Deploy the React frontend to Vercel and configure `VITE_API_URL` to the API URL.

## Important safety and accuracy limits
This is an academic simulation, **not a live emergency service**. Sample hospital/resource data, locations and route weights are illustrative. The map pin records the citizen-selected coordinates; it does not validate an address. It does not contact police, ambulance, fire or rescue agencies. FIR status/reference fields are informational only; only authorized police can register an FIR. Do not enter real personal, medical or police case information. Real operational use requires verified data, PostgreSQL or another managed production database, evidence storage, rate limiting, secure identity and role controls, backups, monitoring, privacy/legal review and agency authorization.
