# weight-balanced-tree-impl

A weight-balanced binary search tree (BB[alpha], Adams'
formulation) - built entirely from scratch - a self-balancing BST
that rebalances by comparing subtree **sizes** rather than
heights, unlike AVL (height difference), red-black (color
invariants), splay (move-to-root) or scapegoat (occasional full
rebuild) trees.

## Decisions worth knowing

- **The balance condition**: every subtree must satisfy
  `size(left) <= DELTA * size(right)` and vice versa, with
  `DELTA = 3` - the constant from Adams' original paper, long used
  in Haskell's `Data.Map`. A violation triggers a single or double
  rotation, the choice decided by comparing the heavier child's own
  two children against a second constant, `RATIO = 2`.
- **Immutable core, mutable-looking API**: the low-level
  `_insert`/`_delete` functions never mutate a node - each returns
  a new subtree sharing untouched parts of the old one. The public
  `WeightBalancedTree` class wraps this in a familiar mutable
  interface by reassigning its own root after each call.

## Usage

```python
from weight_balanced_tree_impl import WeightBalancedTree

tree = WeightBalancedTree()
tree.insert(42, "answer")
tree.get(42)          # "answer"
tree.keys()             # sorted key order
tree.delete(42)
```

## Tests

`pytest` (10 tests, including an explicit balance-invariant
checker run after 500 sequential inserts - the pattern that
degenerates a naive BST into a linked list) plus an end-to-end
demo: a leaderboard scenario built by inserting already-sorted
player ids, and 2000 random operations checked against a plain
`dict` with the invariant verified after every single one.

- `test_many_random_operations_match_a_plain_dict_and_stay_balanced`
  is the strongest available correctness check - matching a plain
  dict across many random operations while asserting the BB[alpha]
  size invariant holds at every node after every operation.

## Known limitations

- No range queries or order-statistics (k-th smallest) - this
  implementation only supports point insert, delete and lookup
  plus a full in-order traversal.
- Keys must be mutually comparable (support `<` and `>`); no
  custom comparator parameter.
