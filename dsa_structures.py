"""
Data Structures & Algorithms used throughout the parking marketplace.

Structures implemented:
  - HashMap                : O(1) user lookup by email / phone
  - BST (Binary Search Tree): range queries for parking by price / size
  - Trie                   : prefix search on area/city names
  - Graph (adjacency list) : "parking near me" via geo-distance edges
  - MinHeap                : cheapest available slots first
  - Queue                  : FIFO booking waitlist when a lot is full
  - Stack                  : undo recent payment / booking

All structures operate on the dataclass-like dicts used by DataStore.
"""
from __future__ import annotations
import heapq
import math
from collections import deque
from typing import Any, Optional


# ---------- HASH MAP ---------- #
class HashMap:
    """Separate-chaining hash map for O(1) average lookups."""

    def __init__(self, capacity: int = 64):
        self.capacity = capacity
        self.buckets: list[list[tuple[str, Any]]] = [[] for _ in range(capacity)]
        self.size = 0

    def _hash(self, key: str) -> int:
        return hash(key) % self.capacity

    def put(self, key: str, value: Any) -> None:
        idx = self._hash(key)
        for i, (k, _) in enumerate(self.buckets[idx]):
            if k == key:
                self.buckets[idx][i] = (key, value)
                return
        self.buckets[idx].append((key, value))
        self.size += 1

    def get(self, key: str) -> Optional[Any]:
        idx = self._hash(key)
        for k, v in self.buckets[idx]:
            if k == key:
                return v
        return None

    def remove(self, key: str) -> bool:
        idx = self._hash(key)
        for i, (k, _) in enumerate(self.buckets[idx]):
            if k == key:
                self.buckets[idx].pop(i)
                self.size -= 1
                return True
        return False

    def values(self) -> list[Any]:
        out = []
        for b in self.buckets:
            for _, v in b:
                out.append(v)
        return out


# ---------- BST ---------- #
class _BSTNode:
    def __init__(self, key: float, value: Any):
        self.key = key
        self.value = value
        self.left: Optional[_BSTNode] = None
        self.right: Optional[_BSTNode] = None


class BST:
    """Binary Search Tree keyed on a numeric field (price, slots, etc.)."""

    def __init__(self):
        self.root: Optional[_BSTNode] = None

    def insert(self, key: float, value: Any) -> None:
        def _insert(node: Optional[_BSTNode], key: float, value: Any) -> _BSTNode:
            if node is None:
                return _BSTNode(key, value)
            if key < node.key:
                node.left = _insert(node.left, key, value)
            elif key > node.key:
                node.right = _insert(node.right, key, value)
            else:
                node.value = value  # replace on equal key
            return node
        self.root = _insert(self.root, key, value)

    def range_query(self, low: float, high: float) -> list[Any]:
        """In-order traversal returning every value whose key is in [low, high]."""
        result: list[Any] = []

        def _walk(node: Optional[_BSTNode]):
            if node is None:
                return
            if low <= node.key:
                _walk(node.left)
            if low <= node.key <= high:
                result.append(node.value)
            if node.key <= high:
                _walk(node.right)

        _walk(self.root)
        return result


# ---------- TRIE ---------- #
class _TrieNode:
    def __init__(self):
        self.children: dict[str, _TrieNode] = {}
        self.is_end: bool = False
        self.words: list[str] = []


class Trie:
    """Prefix tree for auto-complete on area/city names."""

    def __init__(self):
        self.root = _TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word.lower():
            node = node.children.setdefault(ch, _TrieNode())
        node.is_end = True
        node.words.append(word)

    def autocomplete(self, prefix: str) -> list[str]:
        node = self.root
        for ch in prefix.lower():
            if ch not in node.children:
                return []
            node = node.children[ch]
        out: list[str] = []

        def _dfs(n: _TrieNode, path: str):
            if n.is_end:
                for w in n.words:
                    out.append(w)
            for c, child in n.children.items():
                _dfs(child, path + c)

        _dfs(node, prefix.lower())
        return out[:10]


# ---------- GRAPH (adjacency list) ---------- #
class Graph:
    """Undirected weighted graph keyed by parking lot id.
    Edge weight = haversine distance in km between two lots.
    """

    def __init__(self):
        self.adj: dict[str, list[tuple[str, float]]] = {}

    def add_node(self, node_id: str) -> None:
        self.adj.setdefault(node_id, [])

    def add_edge(self, a: str, b: str, weight: float) -> None:
        self.add_node(a)
        self.add_node(b)
        self.adj[a].append((b, weight))
        self.adj[b].append((a, weight))

    def dijkstra(self, start: str, k: int = 5) -> list[tuple[str, float]]:
        """Return k nearest neighbours of `start` ordered by distance."""
        if start not in self.adj:
            return []
        dist: dict[str, float] = {start: 0.0}
        pq: list[tuple[float, str]] = [(0.0, start)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, math.inf):
                continue
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist.get(v, math.inf):
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        # Exclude self, sort, take top-k
        neighbours = sorted(((nid, d) for nid, d in dist.items() if nid != start), key=lambda x: x[1])
        return neighbours[:k]


# ---------- HEAP (cheapest slots) ---------- #
class MinHeap:
    """Wrapper around heapq so callers can push (price, lot) tuples."""

    def __init__(self):
        self._heap: list[tuple[float, Any]] = []

    def push(self, price: float, lot: Any) -> None:
        heapq.heappush(self._heap, (price, lot))

    def pop(self) -> Any:
        return heapq.heappop(self._heap)[1] if self._heap else None

    def peek(self) -> Any:
        return self._heap[0][1] if self._heap else None

    def __len__(self):
        return len(self._heap)


# ---------- QUEUE (waitlist) ---------- #
class WaitlistQueue:
    def __init__(self):
        self._q: deque[tuple[str, str]] = deque()  # (user_id, lot_id)

    def enqueue(self, user_id: str, lot_id: str) -> None:
        self._q.append((user_id, lot_id))

    def dequeue(self) -> Optional[tuple[str, str]]:
        return self._q.popleft() if self._q else None

    def snapshot(self) -> list[tuple[str, str]]:
        return list(self._q)


# ---------- STACK (undo) ---------- #
class UndoStack:
    def __init__(self):
        self._stack: list[dict[str, Any]] = []

    def push(self, action: dict[str, Any]) -> None:
        self._stack.append(action)

    def pop(self) -> Optional[dict[str, Any]]:
        return self._stack.pop() if self._stack else None

    def __len__(self):
        return len(self._stack)
