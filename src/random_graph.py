from __future__ import annotations

from random import Random

from .graph import Graph


def generate_random_graph(
    node_count: int,
    edge_count: int,
    connected: bool,
    seed: int | None = None,
) -> Graph:
    if node_count < 0:
        raise ValueError("node_count must be non-negative")
    if edge_count < 0:
        raise ValueError("edge_count must be non-negative")

    max_edges = node_count * (node_count - 1) // 2
    if edge_count > max_edges:
        raise ValueError("edge_count exceeds the number of possible undirected edges")
    if connected and node_count > 0 and edge_count < node_count - 1:
        raise ValueError("a connected graph needs at least node_count - 1 edges")

    graph = Graph(directed=False)
    node_ids = list(range(1, node_count + 1))
    for node_id in node_ids:
        graph.add_node(node_id, f"node_{node_id}")

    random = Random(seed)
    chosen_edges: set[tuple[int, int]] = set()

    if connected and node_count > 1:
        shuffled_nodes = list(node_ids)
        random.shuffle(shuffled_nodes)
        for index in range(1, len(shuffled_nodes)):
            source = shuffled_nodes[index]
            target = shuffled_nodes[random.randrange(index)]
            chosen_edges.add(_sorted_edge(source, target))

    all_edges = [
        (source, target)
        for source in range(1, node_count + 1)
        for target in range(source + 1, node_count + 1)
        if (source, target) not in chosen_edges
    ]
    random.shuffle(all_edges)

    needed_edges = edge_count - len(chosen_edges)
    chosen_edges.update(all_edges[:needed_edges])

    for source, target in sorted(chosen_edges):
        graph.add_edge(source, target, random.randint(1, 10))

    return graph


def _sorted_edge(source: int, target: int) -> tuple[int, int]:
    return (source, target) if source < target else (target, source)
