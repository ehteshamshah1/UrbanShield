# UrbanShield
**Intelligent Urban Emergency & Disaster Response System**

UrbanShield is a Python DSA portfolio project that demonstrates how core data structures and algorithms can support a simulated urban emergency-response workflow.

## Main DSA implementations
- **Graph:** custom weighted adjacency-list graph; BFS, DFS and Dijkstra shortest path.
- **Hash Table:** custom hash function, separate chaining, insertion, lookup, deletion, load factor and resizing.
- **Binary Search Tree:** insertion, lookup and inorder/preorder/postorder traversals.
- **Singly Linked List:** incident history, append, prepend, deletion and traversal.
- **Binary Search:** iterative search over sorted hospital IDs.
- **Complexity:** Big-O reference and a simple Linear vs Binary Search benchmark.

## Run the CLI
Python 3.10+ recommended.

```bash
python main.py
```

On Windows, if needed:

```bash
py main.py
```

## Run the optional Streamlit dashboard

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## Project structure

```text
UrbanShield/
├── main.py
├── dashboard.py
├── data.py
├── structures/
│   ├── linked_list.py
│   ├── hash_table.py
│   └── bst.py
├── algorithms/
│   ├── binary_search.py
│   ├── graph.py
│   └── complexity.py
└── requirements.txt
```

## Complexity summary

| Component | Main operation | Complexity |
|---|---|---|
| Singly Linked List | Append | O(n); prepend O(1) |
| Hash Table | Lookup | O(1) average, O(n) worst |
| BST | Search | O(log n) average for reasonably balanced data; O(n) worst |
| Binary Search | Search | O(log n), requires sorted data |
| BFS / DFS | Traversal | O(V + E) |
| Dijkstra + binary heap | Shortest path | O((V + E) log V) |

## Important limitations
This is an academic prototype using simulated Karachi locations and illustrative road travel times. It does not use live traffic, verified hospital availability, flood sensors, or emergency-service integrations. It must not be used for real emergency dispatch.

## Suggested portfolio improvements
- Add unit tests and screenshots.
- Add road-closure controls and recompute routes.
- Add a map visualization and persistent storage.
- Document test cases and measured performance.

## Professional interactive dashboard

Install dependencies and launch:

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

The dashboard includes an overview, a schematic interactive road-network graph with Dijkstra route highlighting, incident registration/search, hospital lookup, and a DSA lab showing the custom Hash Table buckets and Linked List history.

**Important:** This is a local academic prototype. The Karachi locations, hospital directory and road travel-time weights are simulated. The network drawing is schematic rather than a geographic map; there is no live traffic, verified hospital availability, hazard scoring, or emergency-service integration.
