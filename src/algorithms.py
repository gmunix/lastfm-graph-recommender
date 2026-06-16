from __future__ import annotations

from collections import deque
from heapq import heappop, heappush
from math import inf
from typing import Callable, Mapping

from .graph import Graph, NodeId


EdgeCostFunction = Callable[[NodeId, NodeId, float], float]


def is_connected(graph: Graph) -> bool:
    if graph.node_count() == 0:
        return True

    if graph.directed:
        return len(weakly_connected_components(graph)) <= 1

    return len(connected_components(graph)) <= 1


def connected_components(graph: Graph) -> list[set[NodeId]]:
    if graph.directed:
        raise ValueError("connected_components requires an undirected graph")

    return _components_from_adjacency(graph, _adjacency_view(graph))


def weakly_connected_components(graph: Graph) -> list[set[NodeId]]:
    return _components_from_adjacency(graph, _undirected_adjacency_view(graph))


def is_eulerian(graph: Graph) -> bool:
    non_isolated_nodes = _non_isolated_nodes(graph)
    if not non_isolated_nodes:
        return True

    if graph.directed:
        component = _reachable_component(non_isolated_nodes[0], _undirected_adjacency_view(graph))
        if component != set(non_isolated_nodes):
            return False

        in_degree = {node: 0 for node in graph.nodes()}
        out_degree = {node: len(graph.neighbors(node)) for node in graph.nodes()}
        for source in graph.nodes():
            for target in graph.neighbors(source):
                in_degree[target] += 1

        return all(in_degree[node] == out_degree[node] for node in graph.nodes())

    component = _reachable_component(non_isolated_nodes[0], _adjacency_view(graph))
    if component != set(non_isolated_nodes):
        return False

    return all(len(graph.neighbors(node)) % 2 == 0 for node in non_isolated_nodes)


def is_acyclic(graph: Graph) -> bool:
    if graph.directed:
        return _is_directed_acyclic(graph)

    return _is_undirected_acyclic(graph)


def closeness_centrality(
    graph: Graph,
    cost: EdgeCostFunction | None = None,
) -> dict[NodeId, float]:
    nodes = list(graph.nodes())
    node_count = graph.node_count()
    if node_count <= 1:
        return {node: 0.0 for node in nodes}

    centrality: dict[NodeId, float] = {}
    adjacency = graph.adjacency()
    for node in nodes:
        distances = _dijkstra_distances(nodes, adjacency, node, cost)
        reachable = [distance for target, distance in distances.items() if target != node and distance < inf]
        if not reachable:
            centrality[node] = 0.0
            continue

        reachable_count = len(reachable)
        distance_sum = sum(reachable)
        scale = reachable_count / (node_count - 1)
        centrality[node] = scale * (reachable_count / distance_sum)

    return centrality


def betweenness_centrality(
    graph: Graph,
    cost: EdgeCostFunction | None = None,
) -> dict[NodeId, float]:
    nodes = list(graph.nodes())
    adjacency = graph.adjacency()
    centrality = {node: 0.0 for node in nodes}

    for source in nodes:
        stack, predecessors, sigma, distances = _brandes_shortest_path_data(nodes, adjacency, source, cost)
        dependency = {node: 0.0 for node in nodes}

        while stack:
            node = stack.pop()
            for predecessor in predecessors[node]:
                dependency_share = (sigma[predecessor] / sigma[node]) * (1.0 + dependency[node])
                dependency[predecessor] += dependency_share
            if node != source:
                centrality[node] += dependency[node]

    if not graph.directed:
        for node in centrality:
            centrality[node] /= 2.0

    return _normalize_betweenness(centrality, graph.directed)


def _components_from_adjacency(graph: Graph, adjacency: dict[NodeId, set[NodeId]]) -> list[set[NodeId]]:
    components: list[set[NodeId]] = []
    visited: set[NodeId] = set()

    for node in graph.nodes():
        if node in visited:
            continue

        component = _reachable_component(node, adjacency)
        visited.update(component)
        components.append(component)

    return components


def _reachable_component(start: NodeId, adjacency: dict[NodeId, set[NodeId]]) -> set[NodeId]:
    visited: set[NodeId] = set()
    queue: deque[NodeId] = deque([start])

    while queue:
        node = queue.popleft()
        if node in visited:
            continue

        visited.add(node)
        for neighbor in adjacency[node]:
            if neighbor not in visited:
                queue.append(neighbor)

    return visited


def _adjacency_view(graph: Graph) -> dict[NodeId, set[NodeId]]:
    return {node: set(graph.neighbors(node)) for node in graph.nodes()}


def _undirected_adjacency_view(graph: Graph) -> dict[NodeId, set[NodeId]]:
    adjacency = {node: set() for node in graph.nodes()}
    for source in graph.nodes():
        for target in graph.neighbors(source):
            adjacency[source].add(target)
            adjacency[target].add(source)
    return adjacency


def _non_isolated_nodes(graph: Graph) -> list[NodeId]:
    if not graph.directed:
        return [node for node in graph.nodes() if graph.neighbors(node)]

    in_degree = {node: 0 for node in graph.nodes()}
    for source in graph.nodes():
        for target in graph.neighbors(source):
            in_degree[target] += 1

    return [node for node in graph.nodes() if graph.neighbors(node) or in_degree[node] > 0]


def _is_undirected_acyclic(graph: Graph) -> bool:
    visited: set[NodeId] = set()

    for start in graph.nodes():
        if start in visited:
            continue

        stack: list[tuple[NodeId, NodeId | None]] = [(start, None)]
        while stack:
            node, parent = stack.pop()
            if node in visited:
                continue

            visited.add(node)
            for neighbor in graph.neighbors(node):
                if neighbor == parent:
                    continue
                if neighbor in visited:
                    return False
                stack.append((neighbor, node))

    return True


def _is_directed_acyclic(graph: Graph) -> bool:
    in_degree = {node: 0 for node in graph.nodes()}
    for source in graph.nodes():
        for target in graph.neighbors(source):
            in_degree[target] += 1

    queue: deque[NodeId] = deque(node for node, degree in in_degree.items() if degree == 0)
    visited_count = 0

    while queue:
        node = queue.popleft()
        visited_count += 1
        for neighbor in graph.neighbors(node):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    return visited_count == graph.node_count()


def _dijkstra_distances(
    nodes: list[NodeId],
    adjacency: Mapping[NodeId, Mapping[NodeId, float]],
    source: NodeId,
    cost: EdgeCostFunction | None,
) -> dict[NodeId, float]:
    distances = {node: inf for node in nodes}
    distances[source] = 0.0
    queue: list[tuple[float, NodeId]] = [(0.0, source)]

    while queue:
        current_distance, node = heappop(queue)
        if current_distance > distances[node]:
            continue

        for neighbor, weight in adjacency[node].items():
            edge_cost = _edge_cost(source=node, target=neighbor, weight=weight, cost=cost)
            candidate = current_distance + edge_cost
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                heappush(queue, (candidate, neighbor))

    return distances


def _brandes_shortest_path_data(
    nodes: list[NodeId],
    adjacency: Mapping[NodeId, Mapping[NodeId, float]],
    source: NodeId,
    cost: EdgeCostFunction | None,
) -> tuple[list[NodeId], dict[NodeId, list[NodeId]], dict[NodeId, float], dict[NodeId, float]]:
    predecessors = {node: [] for node in nodes}
    sigma = {node: 0.0 for node in nodes}
    sigma[source] = 1.0
    distances = {node: inf for node in nodes}
    distances[source] = 0.0
    stack: list[NodeId] = []
    queue: list[tuple[float, int, NodeId]] = [(0.0, 0, source)]
    order = 0

    while queue:
        distance, _, node = heappop(queue)
        if distance > distances[node]:
            continue

        stack.append(node)
        for neighbor, weight in adjacency[node].items():
            edge_cost = _edge_cost(source=node, target=neighbor, weight=weight, cost=cost)
            candidate = distance + edge_cost
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                sigma[neighbor] = sigma[node]
                predecessors[neighbor] = [node]
                order += 1
                heappush(queue, (candidate, order, neighbor))
            elif candidate == distances[neighbor]:
                sigma[neighbor] += sigma[node]
                predecessors[neighbor].append(node)

    return stack, predecessors, sigma, distances


def _edge_cost(
    source: NodeId,
    target: NodeId,
    weight: float,
    cost: EdgeCostFunction | None,
) -> float:
    value = weight if cost is None else cost(source, target, weight)
    if value <= 0:
        raise ValueError("weighted shortest-path algorithms require positive edge costs")
    return float(value)


def _normalize_betweenness(
    centrality: dict[NodeId, float],
    directed: bool,
) -> dict[NodeId, float]:
    node_count = len(centrality)
    if node_count <= 2:
        return centrality

    if directed:
        scale = 1.0 / ((node_count - 1) * (node_count - 2))
    else:
        scale = 2.0 / ((node_count - 1) * (node_count - 2))

    return {node: value * scale for node, value in centrality.items()}
