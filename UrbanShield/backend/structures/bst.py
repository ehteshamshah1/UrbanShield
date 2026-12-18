class TreeNode:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None

class BinarySearchTree:
    """BST keyed by hospital ID."""
    def __init__(self):
        self.root = None

    def insert(self, key, value):
        self.root = self._insert(self.root, key, value)

    def _insert(self, node, key, value):
        if node is None:
            return TreeNode(key, value)
        if key < node.key:
            node.left = self._insert(node.left, key, value)
        elif key > node.key:
            node.right = self._insert(node.right, key, value)
        else:
            node.value = value
        return node

    def search(self, key):
        current = self.root
        while current:
            if key == current.key:
                return current.value
            current = current.left if key < current.key else current.right
        return None

    def inorder(self):
        result = []
        def walk(node):
            if node:
                walk(node.left)
                result.append(node.value)
                walk(node.right)
        walk(self.root)
        return result

    def preorder(self):
        result = []
        def walk(node):
            if node:
                result.append(node.value)
                walk(node.left)
                walk(node.right)
        walk(self.root)
        return result

    def postorder(self):
        result = []
        def walk(node):
            if node:
                walk(node.left)
                walk(node.right)
                result.append(node.value)
        walk(self.root)
        return result
