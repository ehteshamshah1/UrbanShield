"""Python-backed DSA laboratory endpoints for UrbanShield.

All algorithms execute in Python. The React client only requests results and renders them.
This is an academic simulation; sample road weights are illustrative.
"""
from collections import deque
from fastapi import APIRouter, Header, HTTPException
from typing import Optional

from .main import auth, db
from ..backend.data import ROADS, LOCATIONS
from ..backend.algorithms.graph import Graph
from ..backend.structures.linked_list import SinglyLinkedList

router = APIRouter(prefix="/api/dsa", tags=["Python DSA Laboratory"])


class BinaryMinHeap:
    """Array-backed binary min-heap. Lower severity rank means higher priority."""
    def __init__(self):
        self.items = []

    @staticmethod
    def key(item):
        rank = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
        return (rank.get(item.get("severity"), 4), item.get("created_at") or "")

    def push(self, item):
        self.items.append(item)
        i = len(self.items) - 1
        while i > 0:
            parent = (i - 1) // 2
            if self.key(self.items[parent]) <= self.key(self.items[i]):
                break
            self.items[parent], self.items[i] = self.items[i], self.items[parent]
            i = parent

    def pop(self):
        if not self.items:
            return None
        root = self.items[0]
        last = self.items.pop()
        if self.items:
            self.items[0] = last
            i = 0
            while True:
                left, right = 2 * i + 1, 2 * i + 2
                smallest = i
                if left < len(self.items) and self.key(self.items[left]) < self.key(self.items[smallest]):
                    smallest = left
                if right < len(self.items) and self.key(self.items[right]) < self.key(self.items[smallest]):
                    smallest = right
                if smallest == i:
                    break
                self.items[i], self.items[smallest] = self.items[smallest], self.items[i]
                i = smallest
        return root

    def ordered(self):
        result = []
        while self.items:
            result.append(self.pop())
        return result


class IncidentHashTable:
    """Custom separate-chaining hash table; does not use Python dict for lookup."""
    def __init__(self, capacity=11):
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]

    def _index(self, key):
        return sum(ord(char) for char in str(key).lower()) % self.capacity

    def insert(self, key, value):
        bucket = self.buckets[self._index(key)]
        for pair in bucket:
            if pair[0] == str(key).lower():
                pair[1] = value
                return
        bucket.append([str(key).lower(), value])

    def search(self, key):
        for stored_key, value in self.buckets[self._index(key)]:
            if stored_key == str(key).lower():
                return value
        return None

    def snapshot(self):
        return [{"index": i, "keys": [pair[0] for pair in bucket]} for i, bucket in enumerate(self.buckets) if bucket]


def build_graph():
    graph = Graph()
    for location in LOCATIONS:
        graph.add_vertex(location)
    for first, second, minutes in ROADS:
        graph.add_edge(first, second, minutes)
    return graph


@router.get("/priority-queue")
def priority_queue(authorization: Optional[str] = Header(None)):
    auth(authorization)
    with db() as connection:
        incidents = [dict(row) for row in connection.execute(
            "SELECT id,title,type,severity,status,location,created_at FROM incidents"
        )]
    heap = BinaryMinHeap()
    for incident in incidents:
        heap.push(incident)
    ordered = heap.ordered()
    return {
        "algorithm": "Custom Binary Min-Heap",
        "items": ordered,
        "count": len(ordered),
        "complexity": {"insert": "O(log n)", "peek": "O(1)", "extract": "O(log n)", "build_all": "O(n log n)"},
        "implementation": "Python: UrbanShield/api/dsa.py"
    }


@router.get("/hash-lookup")
def hash_lookup(key: str = "", authorization: Optional[str] = Header(None)):
    auth(authorization)
    with db() as connection:
        incidents = [dict(row) for row in connection.execute(
            "SELECT id,title,type,severity,status,location,created_at FROM incidents"
        )]
    table = IncidentHashTable()
    for incident in incidents:
        table.insert(incident["id"], incident)
    found = table.search(key) if key.strip() else None
    return {
        "algorithm": "Custom Hash Table (Separate Chaining)",
        "key": key,
        "found": found,
        "buckets": table.snapshot(),
        "capacity": table.capacity,
        "items": len(incidents),
        "load_factor": round(len(incidents) / table.capacity, 3),
        "complexity": {"average_lookup": "O(1)", "worst_lookup": "O(n)"},
        "implementation": "Python: UrbanShield/api/dsa.py"
    }


@router.get("/graph-traversal")
def graph_traversal(start: str = "Saddar", authorization: Optional[str] = Header(None)):
    auth(authorization)
    graph = build_graph()
    if start not in graph:
        raise HTTPException(400, "Unknown start location")
    return {
        "algorithm": "Graph Traversal",
        "start": start,
        "vertices": graph.vertices(),
        "bfs": graph.bfs(start),
        "dfs": graph.dfs(start),
        "edges": [{"from": a, "to": b, "weight_minutes": w} for a, b, w in ROADS],
        "complexity": {"bfs": "O(V + E)", "dfs": "O(V + E)"},
        "implementation": "Python: UrbanShield/backend/algorithms/graph.py"
    }


@router.get("/linked-list")
def linked_list(incident_id: str = "", authorization: Optional[str] = Header(None)):
    auth(authorization)
    with db() as connection:
        if incident_id:
            rows = connection.execute(
                "SELECT id,actor,action,detail,created_at FROM audit WHERE incident_id=? ORDER BY id",
                (incident_id,)
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT id,actor,action,detail,created_at FROM audit ORDER BY id DESC LIMIT 12"
            ).fetchall()
            rows = list(reversed(rows))
    linked = SinglyLinkedList()
    for row in rows:
        linked.append(dict(row))
    return {
        "algorithm": "Singly Linked List",
        "incident_id": incident_id or None,
        "nodes": linked.to_list(),
        "length": len(linked),
        "complexity": {"append_current_implementation": "O(n)", "search": "O(n)", "traversal": "O(n)"},
        "implementation": "Python: UrbanShield/backend/structures/linked_list.py"
    }


@router.get("/dijkstra")
def dijkstra_route(start: str = "Saddar", end: str = "Malir", authorization: Optional[str] = Header(None)):
    auth(authorization)
    graph = build_graph()
    distance, path = graph.dijkstra(start, end)
    if not path:
        raise HTTPException(404, "No route in demonstration network")
    return {
        "algorithm": "Dijkstra Shortest Path",
        "start": start,
        "end": end,
        "minutes": distance,
        "path": path,
        "source": "Illustrative academic road network",
        "complexity": "O((V + E) log V) with adjacency list and binary heap",
        "implementation": "Python: UrbanShield/backend/algorithms/graph.py"
    }
