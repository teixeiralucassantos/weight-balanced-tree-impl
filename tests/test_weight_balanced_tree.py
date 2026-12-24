import random

from weight_balanced_tree_impl import WeightBalancedTree
from weight_balanced_tree_impl.weight_balanced_tree import _size

_DELTA = 3


def _check_invariant(node, problems):
    if node is None:
        return
    left_size, right_size = _size(node.left), _size(node.right)
    if left_size + right_size > 1:
        if right_size > _DELTA * left_size or left_size > _DELTA * right_size:
            problems.append((node.key, left_size, right_size))
    _check_invariant(node.left, problems)
    _check_invariant(node.right, problems)


class TestWeightBalancedTree:
    def test_starts_empty(self):
        tree = WeightBalancedTree()
        assert len(tree) == 0
        assert tree.get("a") is None

    def test_insert_and_get(self):
        tree = WeightBalancedTree()
        tree.insert("a", 1)
        tree.insert("b", 2)
        assert tree.get("a") == 1
        assert tree.get("b") == 2
        assert tree.get("c") is None

    def test_insert_on_an_existing_key_updates_in_place(self):
        tree = WeightBalancedTree()
        tree.insert("a", 1)
        tree.insert("a", 2)
        assert tree.get("a") == 2
        assert len(tree) == 1

    def test_contains(self):
        tree = WeightBalancedTree()
        tree.insert("a", 1)
        assert "a" in tree
        assert "b" not in tree

    def test_delete_removes_a_key(self):
        tree = WeightBalancedTree()
        tree.insert("a", 1)
        assert tree.delete("a") is True
        assert "a" not in tree
        assert len(tree) == 0

    def test_delete_on_a_missing_key_returns_false(self):
        tree = WeightBalancedTree()
        assert tree.delete("missing") is False

    def test_items_are_in_sorted_key_order(self):
        tree = WeightBalancedTree()
        for key in [5, 1, 8, 3, 9, 2]:
            tree.insert(key, key * 10)
        assert tree.keys() == [1, 2, 3, 5, 8, 9]

    def test_a_sequential_insert_pattern_stays_balanced(self):
        """Inserting keys in already-sorted order is the classic
        stress case that degenerates a naive, unbalanced BST into a
        linked list - the balance invariant must hold throughout."""
        tree = WeightBalancedTree()
        for key in range(500):
            tree.insert(key, key)
        problems = []
        _check_invariant(tree._root, problems)
        assert problems == []
        assert tree.keys() == list(range(500))

    def test_deleting_every_key_leaves_an_empty_tree(self):
        tree = WeightBalancedTree()
        for key in range(50):
            tree.insert(key, key)
        for key in range(50):
            tree.delete(key)
        assert len(tree) == 0
        assert tree.keys() == []


class TestRandomStressAgainstPlainDict:
    def test_many_random_operations_match_a_plain_dict_and_stay_balanced(self):
        """The core correctness property: behavior must match a
        plain dict across many random insert/delete/get sequences,
        and the BB[alpha] size invariant must hold at every node
        after every single operation - exactly what the balance()
        rotation logic must preserve."""
        rng = random.Random(0)
        for trial in range(100):
            tree = WeightBalancedTree()
            reference = {}
            for _ in range(80):
                op = rng.choice(["insert", "delete", "get"])
                key = rng.randint(0, 40)
                if op == "insert":
                    value = rng.randint(0, 1000)
                    tree.insert(key, value)
                    reference[key] = value
                elif op == "delete":
                    assert tree.delete(key) == (key in reference)
                    reference.pop(key, None)
                else:
                    sentinel = object()
                    assert tree.get(key, sentinel) == reference.get(key, sentinel)

                problems = []
                _check_invariant(tree._root, problems)
                assert problems == [], f"trial {trial}: {problems}"
                assert len(tree) == len(reference)
                assert tree.items() == sorted(reference.items())
