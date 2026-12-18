import unittest
from backend.structures.hash_table import HashTable
from backend.structures.linked_list import SinglyLinkedList
from backend.structures.bst import BinarySearchTree
from backend.algorithms.binary_search import binary_search
from backend.algorithms.graph import Graph

class TestUrbanShield(unittest.TestCase):
    def test_hash_table(self):
        table = HashTable(capacity=2)
        table.insert("INC1", {"type": "Flood"})
        table.insert("INC2", {"type": "Fire"})
        self.assertEqual(table.get("INC1")["type"], "Flood")
        self.assertTrue(table.delete("INC2"))
        self.assertIsNone(table.get("INC2"))

    def test_linked_list(self):
        linked = SinglyLinkedList()
        linked.append({"id": "INC1"})
        linked.prepend({"id": "INC0"})
        self.assertEqual(len(linked), 2)
        self.assertTrue(linked.delete_by_id("INC1"))
        self.assertEqual(len(linked), 1)

    def test_bst(self):
        tree = BinarySearchTree()
        tree.insert(20, "A")
        tree.insert(10, "B")
        tree.insert(30, "C")
        self.assertEqual(tree.search(10), "B")
        self.assertEqual([x for x in tree.inorder()], ["B", "A", "C"])

    def test_binary_search(self):
        self.assertEqual(binary_search([1, 3, 5, 7], 5), 2)
        self.assertEqual(binary_search([1, 3, 5, 7], 4), -1)

    def test_graph_dijkstra(self):
        graph = Graph()
        graph.add_edge("A", "B", 4)
        graph.add_edge("B", "C", 3)
        graph.add_edge("A", "C", 10)
        distance, path = graph.dijkstra("A", "C")
        self.assertEqual(distance, 7)
        self.assertEqual(path, ["A", "B", "C"])

if __name__ == "__main__":
    unittest.main()
