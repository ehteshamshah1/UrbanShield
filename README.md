# UrbanShield
**Python-first Urban Emergency & Disaster Response Management — Academic Demonstration**

UrbanShield demonstrates how Data Structures and Algorithms (DSA) and Database Systems concepts can support a simulated emergency-response workflow.

## Streamlit edition (recommended public demo)
The Python-first application is available at `UrbanShield/streamlit_app.py`.

- **Citizen Portal** — sample incident submission, report tracking and hospital directory.
- **Operations Overview** — incident and resource summary.
- **Incident Management** — review, verify and update sample incidents.
- **Python DSA Laboratory** — custom binary min-heap, separate-chaining hash table, BFS, DFS, Dijkstra and singly linked list.
- **Database Explorer** — table browser and read-only SQL for administrators.

The Streamlit interface calls the existing Python classes directly. There is no separate FastAPI server to keep running and no JavaScript DSA implementation. The core DSA implementations remain in:
- `UrbanShield/api/dsa.py` — custom binary min-heap and incident hash table.
- `UrbanShield/backend/algorithms/graph.py` — adjacency-list graph, BFS, DFS and Dijkstra.
- `UrbanShield/backend/structures/linked_list.py` — singly linked list.

## Deploy free on Streamlit Community Cloud
1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
2. Click **Create app** and select this repository.
3. Select branch: `python-dsa-backend`.
4. Set the app file path to: `UrbanShield/streamlit_app.py`.
5. Deploy. Dependencies are declared in `UrbanShield/requirements.txt`; the theme is in `UrbanShield/.streamlit/config.toml`.

Streamlit Community Cloud provides a public `streamlit.app` URL on its free Community Cloud service. Free service limits and availability are controlled by Streamlit and can change.

## Local run
From the `UrbanShield` directory:
```powershell
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

The existing React + FastAPI edition remains in the repository as a separate implementation. It is not required for the Streamlit deployment.

## Demo credentials
- Administrator: `admin / Shield@2026`
- Dispatcher: `dispatcher / Dispatch@2026`
- Responder: `responder / Rescue@2026`

These are demonstration credentials, not production authentication. Do not reuse them for real services.

## Data persistence and limitations
The app currently uses SQLite at `UrbanShield/urbanshield.db`. Streamlit Community Cloud's local app storage is not a persistent database service; sample records may be lost when the app is restarted, rebuilt or put to sleep. Treat the public deployment as a demonstration, not a durable records system. No payment is required to try the Community Cloud free service, but free-tier limits and terms may change.

This is an academic simulation, **not a live emergency service**. Sample hospitals, resources, locations and road weights are illustrative. The app does not contact police, ambulance, fire or rescue agencies. FIR fields are informational only; only authorized police can register an FIR. Do not enter real personal, medical or police case information. Real operational use requires verified data, secure identity and role controls, persistent managed storage, backups, monitoring, privacy/legal review and agency authorization.
