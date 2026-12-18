class HashTable:
    """Custom hash table using separate chaining (lists in buckets)."""
    def __init__(self, capacity=8, max_load_factor=0.75):
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]
        self.size = 0
        self.max_load_factor = max_load_factor

    def _hash(self, key):
        # Polynomial rolling-style hash for string keys.
        value = 0
        for character in str(key):
            value = (value * 31 + ord(character)) % self.capacity
        return value

    def _find_pair(self, bucket, key):
        for index, (stored_key, _) in enumerate(bucket):
            if stored_key == key:
                return index
        return -1

    def insert(self, key, value):
        index = self._hash(key)
        bucket = self.buckets[index]
        pair_index = self._find_pair(bucket, key)
        if pair_index >= 0:
            bucket[pair_index] = (key, value)
            return
        bucket.append((key, value))
        self.size += 1
        if self.load_factor() > self.max_load_factor:
            self._resize()

    def get(self, key):
        bucket = self.buckets[self._hash(key)]
        pair_index = self._find_pair(bucket, key)
        return bucket[pair_index][1] if pair_index >= 0 else None

    def delete(self, key):
        bucket = self.buckets[self._hash(key)]
        pair_index = self._find_pair(bucket, key)
        if pair_index < 0:
            return False
        bucket.pop(pair_index)
        self.size -= 1
        return True

    def load_factor(self):
        return self.size / self.capacity

    def _resize(self):
        old_items = [pair for bucket in self.buckets for pair in bucket]
        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]
        self.size = 0
        for key, value in old_items:
            index = self._hash(key)
            self.buckets[index].append((key, value))
            self.size += 1

    def display(self):
        for index, bucket in enumerate(self.buckets):
            print(index, ":", bucket)
