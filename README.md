# UrbanShield
**Intelligent Urban Emergency & Disaster Response System**

UrbanShield is a Python-based academic portfolio prototype demonstrating how data structures and algorithms can support a simulated urban emergency-response workflow. The Streamlit dashboard visualizes the DSA implementation.

## Technology stack
- Python — application logic and DSA implementation
- Streamlit — interactive web dashboard
- Pandas — tabular data handling
- Plotly — interactive charts and network visualization

## Project structure
```text
UrbanShield/
├── frontend/                 # Streamlit user interface
│   └── dashboard.py
├── backend/                  # Application logic and DSA implementation
│   ├── main.py
│   ├── data.py
│   ├── algorithms/            # Graph, BFS, DFS, Dijkstra, Binary Search
│   └── structures/            # Hash Table, BST, Linked List
├── data/                     # Reserved for external dataset files
├── tests/                    # Unit tests
├── docs/                     # Project documentation and report notes
├── requirements.txt
└── README.md
```

## Run on Windows
Open terminal in the project root (same folder as requirements.txt), then run:
```powershell
python -m pip install -r requirements.txt
python -m streamlit run frontend/dashboard.py
```
Dashboard URL: `http://localhost:8501`

## Run CLI
```powershell
python -m backend.main
```

## Run tests
```powershell
python -m unittest discover -s tests -v
```

## DSA concepts demonstrated
- Graph: adjacency list, BFS, DFS and Dijkstra shortest path
- Hash Table: separate chaining, lookup, deletion and resizing
- Binary Search Tree: insertion, search and traversals
- Singly Linked List: incident history operations
- Binary Search: iterative search over sorted hospital IDs
- Complexity: Big-O reference and linear-vs-binary benchmark

## Limitations
All Karachi locations, hospital records and road travel times are simulated and illustrative. The route finder calculates shortest illustrative travel time, not the safest route. There is no live traffic, verified hospital availability, hazard scoring, live emergency-service integration or persistent database. Do not use this prototype for real emergency dispatch.

See `docs/REPORT_NOTES.md` for academic report guidance and `docs/RUN_DASHBOARD.txt` for quick-start instructions.
