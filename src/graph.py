from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Dict, Hashable, Iterable, Mapping


NodeId = Hashable


@dataclass
class Graph:
    directed: bool = False
    _labels: Dict[NodeId, str] = field(default_factory=dict)
    _adjacency: Dict[NodeId, Dict[NodeId, float]] = field(default_factory=dict)
    _adjacency_views: Dict[NodeId, Mapping[NodeId, float]] = field(default_factory=dict, init=False, repr=False)

    def __post_init__(self) -> None:
        self._adjacency_views = {
            node_id: MappingProxyType(neighbors)
            for node_id, neighbors in self._adjacency.items()
        }

    def add_node(self, node_id: NodeId, label: str | None = None) -> None:
        if node_id not in self._labels:
            self._labels[node_id] = str(node_id) if label is None else label
            self._adjacency[node_id] = {}
            self._adjacency_views[node_id] = MappingProxyType(self._adjacency[node_id])
            return

        if label is not None:
            self._labels[node_id] = label

    def add_edge(self, source: NodeId, target: NodeId, weight: float = 1.0) -> None:
        self.add_node(source)
        self.add_node(target)
        self._adjacency[source][target] = weight
        if not self.directed:
            self._adjacency[target][source] = weight

    def node_label(self, node_id: NodeId) -> str:
        return self._labels[node_id]

    def edge_weight(self, source: NodeId, target: NodeId) -> float:
        return self._adjacency[source][target]

    def nodes(self) -> Iterable[NodeId]:
        return self._labels.keys()

    def neighbors(self, node_id: NodeId) -> Mapping[NodeId, float]:
        return self._adjacency_views[node_id]

    def adjacency(self) -> Mapping[NodeId, Mapping[NodeId, float]]:
        return self._adjacency_views

    def node_count(self) -> int:
        return len(self._labels)

    def edge_count(self) -> int:
        total = sum(len(neighbors) for neighbors in self._adjacency.values())
        return total if self.directed else total // 2

    def edges(self) -> list[tuple[NodeId, NodeId, float]]:
        edges: list[tuple[NodeId, NodeId, float]] = []
        seen: set[frozenset[NodeId]] = set()
        for source, neighbors in self._adjacency.items():
            for target, weight in neighbors.items():
                if self.directed:
                    edges.append((source, target, weight))
                    continue

                marker = frozenset((source, target))
                if marker in seen:
                    continue
                seen.add(marker)
                edges.append((source, target, weight))
        return edges
