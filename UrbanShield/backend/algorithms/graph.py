import heapq

class Graph:
    """Undirected weighted graph using an adjacency list."""
    def __init__(self):
        self.adjacency = {}

    def add_vertex(self, vertex):
        self.adjacency.setdefault(vertex, {})

    def add_edge(self, first, second, weight):
        if weight < 0:
            raise ValueError("Dijkstra requires non-negative edge weights.")
        self.add_vertex(first)
        self.add_vertex(second)
        self.adjacency[first][second] = weight
        self.adjacency[second][first] = weight

    def remove_edge(self, first, second):
        self.adjacency.get(first, {}).pop(second, None)
        self.adjacency.get(second, {}).pop(first, None)

    def vertices(self):
        return list(self.adjacency.keys())

    def __contains__(self, vertex):
        return vertex in self.adjacency

    def bfs(self, start):
        if start not in self.adjacency:
            return []
        visited = {start}
        queue = [start]
        order = []
        front = 0
        while front < len(queue):
            vertex = queue[front]
            front += 1
            order.append(vertex)
            for neighbor in self.adjacency[vertex]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return order

    def dfs(self, start):
        if start not in self.adjacency:
            return []
        visited, order = set(), []
        def visit(vertex):
            visited.add(vertex)
            order.append(vertex)
            for neighbor in self.adjacency[vertex]:
                if neighbor not in visited:
                    visit(neighbor)
        visit(start)
        return order

    def dijkstra(self, start, destination):
        if start not in self.adjacency or destination not in self.adjacency:
            return float("inf"), []
        distances = {vertex: float("inf") for vertex in self.adjacency}
        previous = {}
        distances[start] = 0
        priority_queue = [(0, start)]
        while priority_queue:
            current_distance, current = heapq.heappop(priority_queue)
            if current_distance != distances[current]:
                continue
            if current == destination:
                break
            for neighbor, weight in self.adjacency[current].items():
                new_distance = current_distance + weight
                if new_distance < distances[neighbor]:
                    distances[neighbor] = new_distance
                    previous[neighbor] = current
                    heapq.heappush(priority_queue, (new_distance, neighbor))
        if distances[destination] == float("inf"):
            return float("inf"), []
        path, current = [], destination
        while current != start:
            path.append(current)
            current = previous[current]
        path.append(start)
        path.reverse()
        return distances[destination], path

    def display(self):
        for vertex, neighbors in self.adjacency.items():
            print(f"{vertex}: {neighbors}")
