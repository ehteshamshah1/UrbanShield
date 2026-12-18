from .data import LOCATIONS, ROADS, HOSPITALS
from .structures.linked_list import SinglyLinkedList
from .structures.hash_table import HashTable
from .structures.bst import BinarySearchTree
from .algorithms.graph import Graph
from .algorithms.binary_search import binary_search
from .algorithms.complexity import benchmark_searches

def build_system():
    graph = Graph()
    for location in LOCATIONS:
        graph.add_vertex(location)
    for a, b, minutes in ROADS:
        graph.add_edge(a, b, minutes)
    return graph

def seed_hospitals(bst):
    for hospital in HOSPITALS:
        bst.insert(hospital["id"], hospital)

def show_locations(graph):
    print("\nCITY LOCATIONS")
    for name in graph.vertices():
        print("-", name)

def report_incident(table, history):
    print("\nREPORT AN INCIDENT")
    incident_id = input("Incident ID (e.g. INC101): ").strip().upper()
    if not incident_id:
        print("Incident ID cannot be empty.")
        return
    if table.get(incident_id) is not None:
        print("That incident ID already exists.")
        return
    location = input("Location: ").strip()
    incident_type = input("Type (Flood/Accident/Fire/Medical): ").strip().title()
    severity = input("Severity (Low/Medium/High): ").strip().title()
    record = {"id": incident_id, "location": location,
              "type": incident_type or "Unspecified",
              "severity": severity or "Unspecified"}
    table.insert(incident_id, record)
    history.append(record)
    print("Incident recorded successfully.")

def search_incident(table):
    key = input("Enter incident ID: ").strip().upper()
    result = table.get(key)
    print(result if result else "Incident not found.")

def show_history(history):
    print("\nRECENT INCIDENT HISTORY")
    if len(history) == 0:
        print("No incidents recorded yet.")
    else:
        history.display()

def hospital_search(bst):
    try:
        hospital_id = int(input("Enter hospital ID: "))
    except ValueError:
        print("Please enter a numeric hospital ID.")
        return
    result = bst.search(hospital_id)
    print(result if result else "Hospital not found.")

def route_menu(graph):
    start = input("Start location: ").strip().title()
    end = input("Destination: ").strip().title()
    if start not in graph or end not in graph:
        print("Unknown location. Choose a location from the city list.")
        return
    distance, path = graph.dijkstra(start, end)
    if not path:
        print("No route available.")
    else:
        print("Fastest available route:", " -> ".join(path))
        print(f"Estimated travel time: {distance} minutes (simulated data)")

def search_hospital_binary():
    sorted_hospitals = sorted(HOSPITALS, key=lambda h: h["id"])
    try:
        target = int(input("Enter hospital ID: "))
    except ValueError:
        print("Please enter a numeric ID.")
        return
    ids = [h["id"] for h in sorted_hospitals]
    index = binary_search(ids, target)
    print(sorted_hospitals[index] if index != -1 else "Hospital not found.")

def explore_graph(graph):
    start = input("Starting location: ").strip().title()
    if start not in graph:
        print("Unknown location.")
        return
    print("BFS:", " -> ".join(graph.bfs(start)))
    print("DFS:", " -> ".join(graph.dfs(start)))

def main():
    graph = build_system()
    incidents = HashTable()
    history = SinglyLinkedList()
    hospitals = BinarySearchTree()
    seed_hospitals(hospitals)

    while True:
        print("""
========== URBANSHIELD ==========
1. View city locations
2. Report new incident
3. Search incident (Hash Table)
4. View incident history (Linked List)
5. Search hospital (BST)
6. Search hospital (Binary Search)
7. Explore city (BFS and DFS)
8. Find safest available route (Dijkstra)
9. Show graph adjacency list
10. Compare search performance
0. Exit
=================================
""")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            show_locations(graph)
        elif choice == "2":
            report_incident(incidents, history)
        elif choice == "3":
            search_incident(incidents)
        elif choice == "4":
            show_history(history)
        elif choice == "5":
            hospital_search(hospitals)
        elif choice == "6":
            search_hospital_binary()
        elif choice == "7":
            explore_graph(graph)
        elif choice == "8":
            route_menu(graph)
        elif choice == "9":
            graph.display()
        elif choice == "10":
            print(benchmark_searches())
        elif choice == "0":
            print("Thank you for using UrbanShield.")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    main()
