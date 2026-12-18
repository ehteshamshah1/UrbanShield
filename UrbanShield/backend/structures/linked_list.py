class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class SinglyLinkedList:
    """Custom singly linked list for incident history."""
    def __init__(self):
        self.head = None
        self._size = 0

    def append(self, data):
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node
        self._size += 1

    def prepend(self, data):
        new_node = Node(data)
        new_node.next = self.head
        self.head = new_node
        self._size += 1

    def delete_by_id(self, incident_id):
        current = self.head
        previous = None
        while current:
            if current.data.get("id") == incident_id:
                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next
                self._size -= 1
                return True
            previous, current = current, current.next
        return False

    def display(self):
        current = self.head
        while current:
            print(current.data)
            current = current.next

    def to_list(self):
        result, current = [], self.head
        while current:
            result.append(current.data)
            current = current.next
        return result

    def __len__(self):
        return self._size
