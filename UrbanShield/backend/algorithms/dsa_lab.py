"""Python implementations used by the UrbanShield DSA Laboratory.

All records and route weights are illustrative academic demo data.
"""
from collections import deque


class BinaryMinHeap:
    """Binary min-heap ordered by severity, then creation time."""
    PRIORITY = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}

    def __init__(self):
        self.items = []

    def _key(self, item):
        return (self.PRIORITY.get(item.get("severity"), 9), item.get("created_at") or "")

    def push(self, item):
        self.items.append(item)
        child = len(self.items) - 1
        while child:
            parent = (child - 1) // 2
            if self._key(self.items[parent]) <= self._key(self.items[child]):
                break
            self.items[parent], self.items[child] = self.items[child], self.items[parent]
            child = parent

    def pop(self):
        if not self.items:
            return None
        root = self.items[0]
        last = self.items.pop()
        if self.items:
            self.items[0] = last
            parent = 0
            while True:
                left, right = 2 * parent + 1, 2 * parent + 2
                smallest = parent
                if left < len(self.items) and self._key(self.items[left]) < self._key(self.items[smallest]):
                    smallest = left
                if right < len(self.items) and self._key(self.items[right]) < self._key(self.items[smallest]):
                    smallest = right
                if smallest == parent:
                    break
                self.items[parent], self.items[smallest] = self.items[smallest], self.items[parent]
                parent = smallest
        return root

    def ordered_items(self):
        clone = BinaryMinHeap()
        for item in self.items:
            clone.push(item)
        result = []
        while clone.items:
            result.append(clone.pop())
        return result


class IncidentHashTable:
    """Separate-chaining hash table for incident reference lookup."""
    def __init__(self, capacity=7):
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]

    def _index(self, key):
        return sum(ord(char) for char in str(key)) % self.capacity

    def insert(self, key, value):
        bucket = self.buckets[self._index(key)]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        bucket.append([key, value])

    def get(self, key):
        for stored_key, value in self.buckets[self._index(key)]:
            if stored_key == key:
                return value
        return None

    def bucket_summary(self):
        return [{"bucket": index, "keys": [pair[0] for pair in bucket]}
                for index, bucket in enumerate(self.buckets)]


def build_incident_hash_table(incidents):
    table = IncidentHashTable()
    for incident in incidents:
        table.insert(incident.get("id", ""), incident)
    return table
