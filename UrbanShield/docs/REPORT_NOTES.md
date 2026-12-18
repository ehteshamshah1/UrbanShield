# UrbanShield — Project Report Notes

## Problem statement
Urban emergencies can involve multiple incident reports, resource directories and road-network decisions. This prototype demonstrates how data structures and graph algorithms can organize simulated incident data and calculate routes over a weighted city network.

## Objectives
1. Store and retrieve incident records efficiently.
2. Maintain an incident history using a linked list.
3. Organize hospital records using a binary search tree.
4. Search sorted hospital IDs using binary search.
5. Represent a road network using a weighted graph.
6. Explore locations using BFS and DFS.
7. Calculate a minimum-weight route using Dijkstra's algorithm.
8. Explain and compare time complexity.

## Data structures
- Hash Table with separate chaining.
- Singly Linked List.
- Binary Search Tree.
- Weighted undirected Graph using adjacency lists.

## Algorithms
- Iterative Binary Search.
- Breadth-First Search.
- Depth-First Search.
- Dijkstra's shortest path.

## Complexity
- Hash lookup: O(1) average, O(n) worst.
- Linked-list traversal: O(n).
- BST search: O(log n) average under balanced-like shape, O(n) worst.
- Binary search: O(log n).
- BFS / DFS: O(V + E).
- Dijkstra using a binary heap: O((V + E) log V).

## Testing checklist
- Add a new incident and retrieve it by ID.
- Try inserting a duplicate incident ID.
- Check incident history.
- Search an existing and missing hospital ID.
- Run BFS and DFS from different locations.
- Find a route between two connected locations.
- Search a hospital ID that exists and one that does not.
- Compare search timings for a sorted dataset.

## Limitations and ethics
The city network, hospital list and travel times are simulated and illustrative. No live traffic, actual road closures, verified hospital capacity or official emergency-service data are connected. The application is an educational demonstration, not an operational public-safety system.
