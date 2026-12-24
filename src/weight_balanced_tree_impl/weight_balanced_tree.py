"""Weight-balanced binary search tree (BB[alpha], Adams' formulation)
- built from scratch - a self-balancing BST that rebalances by
comparing subtree **sizes** rather than heights, unlike AVL (height
difference), red-black (color invariants), splay (move-to-root) or
scapegoat (occasional full rebuild) trees elsewhere in this
collection.

## The balance condition

Every subtree must satisfy `size(left) <= DELTA * size(right)` and
`size(right) <= DELTA * size(left)` (with `DELTA = 3`, the constant
from Adams' original paper, long used in Haskell's `Data.Map`).
Whenever an insert or delete would violate this at some node, a
single or double rotation restores it - the choice between the two
is itself decided by comparing the sizes of the heavier child's own
two children against a second constant, `RATIO = 2`.

## Immutable core, mutable-looking API

The low-level `_insert`/`_delete` functions never mutate a node -
each returns a new subtree sharing untouched parts of the old one,
which keeps the rebalancing logic simple to reason about and test
in isolation. The public `WeightBalancedTree` class wraps this in
the usual mutable-feeling `insert`/`delete`/`get` interface by just
reassigning its own root reference after each call.
"""

from __future__ import annotations

__all__ = ["WeightBalancedTree"]

_DELTA = 3
_RATIO = 2


class _Node:
    __slots__ = ("key", "value", "left", "right", "size")

    def __init__(self, key, value, left, right):
        self.key = key
        self.value = value
        self.left = left
        self.right = right
        self.size = 1 + _size(left) + _size(right)


def _size(node) -> int:
    return node.size if node is not None else 0


def _make(key, value, left, right) -> _Node:
    return _Node(key, value, left, right)


def _rotate_left(node: _Node) -> _Node:
    right = node.right
    new_left = _make(node.key, node.value, node.left, right.left)
    return _make(right.key, right.value, new_left, right.right)


def _rotate_right(node: _Node) -> _Node:
    left = node.left
    new_right = _make(node.key, node.value, left.right, node.right)
    return _make(left.key, left.value, left.left, new_right)


def _balance(key, value, left, right) -> _Node:
    left_size = _size(left)
    right_size = _size(right)

    if left_size + right_size <= 1:
        return _make(key, value, left, right)

    if right_size > _DELTA * left_size:
        if _size(right.left) < _RATIO * _size(right.right):
            return _rotate_left(_make(key, value, left, right))
        return _rotate_left(_make(key, value, left, _rotate_right(right)))

    if left_size > _DELTA * right_size:
        if _size(left.right) < _RATIO * _size(left.left):
            return _rotate_right(_make(key, value, left, right))
        return _rotate_right(_make(key, value, _rotate_left(left), right))

    return _make(key, value, left, right)


def _insert(node, key, value):
    if node is None:
        return _make(key, value, None, None)
    if key < node.key:
        return _balance(node.key, node.value, _insert(node.left, key, value), node.right)
    if key > node.key:
        return _balance(node.key, node.value, node.left, _insert(node.right, key, value))
    return _make(key, value, node.left, node.right)


def _delete_min(node):
    if node.left is None:
        return node.key, node.value, node.right
    key, value, new_left = _delete_min(node.left)
    return key, value, _balance(node.key, node.value, new_left, node.right)


def _delete(node, key):
    if node is None:
        return None
    if key < node.key:
        return _balance(node.key, node.value, _delete(node.left, key), node.right)
    if key > node.key:
        return _balance(node.key, node.value, node.left, _delete(node.right, key))

    if node.left is None:
        return node.right
    if node.right is None:
        return node.left
    succ_key, succ_value, new_right = _delete_min(node.right)
    return _balance(succ_key, succ_value, node.left, new_right)


def _get(node, key):
    while node is not None:
        if key < node.key:
            node = node.left
        elif key > node.key:
            node = node.right
        else:
            return node.value, True
    return None, False


def _in_order(node):
    if node is None:
        return
    yield from _in_order(node.left)
    yield node.key, node.value
    yield from _in_order(node.right)


class WeightBalancedTree:
    """A sorted mutable mapping balanced by subtree size."""

    def __init__(self) -> None:
        self._root: _Node | None = None

    def __len__(self) -> int:
        return _size(self._root)

    def insert(self, key, value) -> None:
        self._root = _insert(self._root, key, value)

    def delete(self, key) -> bool:
        value, found = _get(self._root, key)
        if not found:
            return False
        self._root = _delete(self._root, key)
        return True

    def get(self, key, default=None):
        value, found = _get(self._root, key)
        return value if found else default

    def __contains__(self, key) -> bool:
        _value, found = _get(self._root, key)
        return found

    def items(self):
        return list(_in_order(self._root))

    def keys(self):
        return [key for key, _value in _in_order(self._root)]
