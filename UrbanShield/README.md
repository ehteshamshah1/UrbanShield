# UrbanShield
**Emergency Intelligence & Response Management — Academic Demonstration**

UrbanShield now contains two interfaces: the original Streamlit DSA lab and a separate React command-center application backed by a FastAPI service.

## New command-center application
- Welcome/login screen with role-based demo accounts
- Overview, incident register, resource status, hospital directory, analytics, audit log and settings
- Incident creation, assignment, priority/status updates and lifecycle tracking
- SQLite persistence for incidents, resource status and audit history
- Dijkstra route planning using the existing Python graph implementation
- Coordinated Midnight, Light and Ocean themes
- Responsive layout for desktop and mobile

## Run the new application locally (Windows)
Open two terminals.

**Terminal 1 — API**
```powershell
cd UrbanShield
python -m pip install -r requirements.txt
python -m uvicorn api.main:app --reload --port 8000
```
API documentation: http://localhost:8000/docs

**Terminal 2 — web interface**
```powershell
cd web
npm install
npm run dev
```
Open the Vite URL printed in the terminal (normally http://localhost:5173).

## Demo accounts
- Administrator: `admin` / `Shield@2026`
- Dispatcher: `dispatcher` / `Dispatch@2026`
- Field responder: `responder` / `Rescue@2026`

These credentials and in-memory bearer tokens are for local academic demonstration only. They are not production authentication. Before any real deployment, replace them with secure password hashing, managed identity, persistent sessions, role/permission enforcement, HTTPS, database migrations, backups, monitoring and tested operational procedures.

## Existing DSA implementation
The original Python modules remain in `backend/algorithms` and `backend/structures`. The API calls the existing Graph/Dijkstra implementation for route estimates. The Streamlit DSA dashboard remains available as a separate academic interface.

## Data and safety limitations
All sample resources, hospitals, capacity notes and road weights are illustrative. The map shown in the new UI is a schematic district network, not a live GIS map. No live responder GPS, verified hospital capacity, traffic, emergency dispatch provider or emergency-service integration is connected. Do not use this academic prototype to coordinate real emergencies.

## Original Streamlit interface
```powershell
python -m streamlit run frontend/dashboard.py
```
