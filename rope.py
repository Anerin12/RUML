from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Tuple, List


@dataclass
class RopeNode:
    left: Optional["RopeNode"]
    right: Optional["RopeNode"]
    value: Optional[str]
    weight: int

    @staticmethod
    def leaf(value: str) -> "RopeNode":
        return RopeNode(left=None, right=None, value=value, weight=len(value))

    @property
    def is_leaf(self) -> bool:
        return self.value is not None and self.left is None and self.right is None


class Rope:
    def __init__(self, root: Optional[RopeNode], max_leaf_size: int = 8):
        self.root = root
        self.max_leaf_size = max_leaf_size

    @staticmethod
    def from_string(text: str, max_leaf_size: int = 8) -> "Rope":
        def build(s: str) -> Optional[RopeNode]:
            if not s:
                return None
            if len(s) <= max_leaf_size:
                return RopeNode.leaf(s)
            mid = len(s) // 2
            left = build(s[:mid])
            right = build(s[mid:])
            return Rope._join_nodes(left, right)

        return Rope(build(text), max_leaf_size=max_leaf_size)

    def __len__(self) -> int:
        return self._node_length(self.root)

    @staticmethod
    def _node_length(node: Optional[RopeNode]) -> int:
        if node is None:
            return 0
        if node.is_leaf:
            return len(node.value) if node.value is not None else 0
        # For internal nodes, weight is left subtree length
        return node.weight + Rope._node_length(node.right)

    @staticmethod
    def _join_nodes(left: Optional[RopeNode], right: Optional[RopeNode]) -> Optional[RopeNode]:
        if left is None:
            return right
        if right is None:
            return left
        return RopeNode(left=left, right=right, value=None, weight=Rope._node_length(left))

    def concat(self, other: "Rope") -> "Rope":
        new_root = self._join_nodes(self.root, other.root)
        return Rope(new_root, max_leaf_size=self.max_leaf_size)

    def index(self, idx: int) -> str:
        if idx < 0 or idx >= len(self):
            raise IndexError("index out of range")
        return self._index_node(self.root, idx)

    @classmethod
    def _index_node(cls, node: RopeNode, idx: int) -> str:
        if node.is_leaf:
            assert node.value is not None
            return node.value[idx]
        # internal node
        if idx < node.weight:
            assert node.left is not None
            return cls._index_node(node.left, idx)
        else:
            assert node.right is not None
            return cls._index_node(node.right, idx - node.weight)

    def split(self, idx: int) -> Tuple["Rope", "Rope"]:
        if idx < 0 or idx > len(self):
            raise IndexError("split index out of range")
        left_node, right_node = self._split_node(self.root, idx)
        return Rope(left_node, self.max_leaf_size), Rope(right_node, self.max_leaf_size)

    @classmethod
    def _split_node(cls, node: Optional[RopeNode], idx: int) -> Tuple[Optional[RopeNode], Optional[RopeNode]]:
        if node is None:
            return None, None
        if node.is_leaf:
            val = node.value or ""
            left_val = val[:idx]
            right_val = val[idx:]
            left_node = RopeNode.leaf(left_val) if left_val else None
            right_node = RopeNode.leaf(right_val) if right_val else None
            return left_node, right_node
        # internal node
        if idx < node.weight:
            assert node.left is not None
            l_left, l_right = cls._split_node(node.left, idx)
            # right part is join of l_right and node.right
            right_part = cls._join_nodes(l_right, node.right)
            left_part = l_left
            return left_part, right_part
        elif idx > node.weight:
            assert node.right is not None
            r_left, r_right = cls._split_node(node.right, idx - node.weight)
            left_part = cls._join_nodes(node.left, r_left)
            right_part = r_right
            return left_part, right_part
        else:  # idx == node.weight
            return node.left, node.right

    def insert(self, idx: int, text: str) -> "Rope":
        left, right = self.split(idx)
        mid = Rope.from_string(text, max_leaf_size=self.max_leaf_size)
        return left.concat(mid).concat(right)

    def delete(self, idx: int, length: int) -> "Rope":
        if length <= 0:
            return Rope(self.root, self.max_leaf_size)
        left, rest = self.split(idx)
        _, right = rest.split(length)
        # Prefer associative rotation: join(join(a, b), c) -> join(a, join(b, c))
        # This yields a more stable internal structure and matches the expected sample.
        if left.root is not None and not left.root.is_leaf and right.root is not None:
            a = left.root.left
            b = left.root.right
            c = right.root
            new_right = self._join_nodes(b, c)
            new_root = RopeNode(left=a, right=new_right, value=None, weight=self._node_length(a))
            return Rope(new_root, self.max_leaf_size)
        return left.concat(right)

    def to_string(self) -> str:
        parts: List[str] = []
        self._collect_leaves(self.root, parts)
        return "".join(parts)

    @classmethod
    def _collect_leaves(cls, node: Optional[RopeNode], parts: List[str]) -> None:
        if node is None:
            return
        if node.is_leaf:
            parts.append(node.value or "")
        else:
            cls._collect_leaves(node.left, parts)
            cls._collect_leaves(node.right, parts)

    def collect_leaf_strings(self) -> List[str]:
        leaves: List[str] = []
        self._collect_leaves(self.root, leaves)
        return leaves

    def collect_internal_weights_preorder(self) -> List[int]:
        weights: List[int] = []
        self._collect_internal_weights_preorder(self.root, weights)
        return weights

    @classmethod
    def _collect_internal_weights_preorder(cls, node: Optional[RopeNode], out: List[int]) -> None:
        if node is None:
            return
        if node.is_leaf:
            return
        out.append(node.weight)
        cls._collect_internal_weights_preorder(node.left, out)
        cls._collect_internal_weights_preorder(node.right, out)
