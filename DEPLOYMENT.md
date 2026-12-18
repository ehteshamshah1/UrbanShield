# UrbanShield deployment

## Architecture
- Frontend: React + Vite, deployed on Netlify from the `web/` directory.
- API: FastAPI + Python, deployed on Railway from the `UrbanShield/` directory.
- Data: SQLite for the academic demo. Attach a Railway Volume mounted at `/data` and set `URBANSHIELD_DB=/data/urbanshield.db` if demo data must survive service restarts.
- Map: Leaflet + OpenStreetMap tiles.
- DSA: Binary min-heap, separate-chaining hash table, BFS, DFS, Dijkstra and linked-list implementation execute in Python. The React DSA Laboratory calls the API and displays the returned results.

## 1. Deploy the Python API on Railway
1. Open Railway and choose **New Project → Deploy from GitHub repo**.
2. Select `ehteshamshah1/UrbanShield`.
3. Open the API service settings and set **Root Directory** to `/UrbanShield`.
4. Railway uses `railway.json` for the build, start command and `/api/health` health check.
5. Add these variables in the service's Variables panel:
   - `APP_ENV=production`
   - `URBANSHIELD_DB=/data/urbanshield.db`
   - `ADMIN_PASSWORD` = a new private demo password
   - `DISPATCHER_PASSWORD` = a new private demo password
   - `RESPONDER_PASSWORD` = a new private demo password
   - `CORS_ORIGINS` = the exact Netlify site URL, after the frontend is deployed.
6. In Railway Volumes, create a volume mounted at `/data` if you want the SQLite demo database to persist.
7. Generate a public domain for the service. Test `https://YOUR-API-DOMAIN/api/health`; it should return JSON with status `ok`.

## 2. Deploy the React website on Netlify
1. Open Netlify and choose **Add new site → Import an existing project**.
2. Connect GitHub and select `ehteshamshah1/UrbanShield`.
3. The repository's `netlify.toml` configures the `web/` base directory, Vite build and single-page-app route fallback.
4. In Site configuration → Environment variables, add `VITE_API_URL` with your Railway API URL (no trailing slash).
5. Deploy the site. Netlify will provide the public website URL.
6. Return to Railway and set `CORS_ORIGINS` to that exact Netlify URL, then redeploy the API.

## 3. Verify the deployed application
- Open the Netlify URL and load the Citizen Portal.
- Submit a clearly labelled fictional test report; do not use real personal or medical data.
- Sign in with the private demo credentials configured in Railway.
- Check Overview, Incidents, Resources, Database Explorer and DSA Laboratory.
- In DSA Laboratory, test the Python priority queue, hash lookup, BFS/DFS and Dijkstra.
- Confirm the API health endpoint responds successfully.

## Academic implementation
- **Python OOP:** Graph, BinaryMinHeap, IncidentHashTable, Node and SinglyLinkedList classes.
- **DSA:** heap-based priority ordering, hash-table lookup with separate chaining, graph traversal (BFS/DFS), weighted shortest path (Dijkstra), and linked-list traversal.
- **SQL / Database Systems:** SQLite relational tables, SQL queries, schema inspection, and read-only query console.
- **Frontend:** React is the presentation layer. It calls the Python API; core DSA operations are executed by Python, not by browser-side JavaScript.

## Important limitations and security
UrbanShield is an academic simulation, not a live emergency service. Locations, hospital listings, resource availability and travel times are illustrative. It does not contact emergency agencies or validate real-world capacity. Never enter real citizen, medical, phone or police case information.

Use newly created demo passwords; never publish them in the repository or share them in screenshots. The demo API uses in-memory authentication tokens and is not hardened for production emergency operations. Real operational use would require security review, persistent managed database design, password hashing, token expiry/revocation, rate limiting, privacy/legal review, monitoring, backups and agency authorization.

## Local development
The API is started from the `UrbanShield/` folder with:
```bash
pip install -r requirements.txt
uvicorn api.main:app --reload
```
The frontend is started from `web/` with:
```bash
npm install
npm run dev
```
