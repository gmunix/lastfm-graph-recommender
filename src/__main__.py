from __future__ import annotations

import argparse
from math import inf
import sys
from pathlib import Path

from .algorithms import (
    betweenness_centrality,
    closeness_centrality,
    connected_components,
    is_acyclic,
    is_connected,
    is_eulerian,
    weakly_connected_components,
)
from .dataset import DEFAULT_MIN_EDGES, DEFAULT_MIN_NODES, build_filtered_lastfm_graph
from .graph import Graph
from .pajek import load_pajek
from .pajek import save_pajek
from .random_graph import generate_random_graph
from .recommender import recommend_artists


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(sys.argv[1:] if argv is None else argv)

    if args.command == "prepare-lastfm":
        graph = build_filtered_lastfm_graph(
            args.raw_directory,
            min_nodes=args.min_nodes,
            min_edges=args.min_edges,
        )
        if args.output is not None:
            save_pajek(graph, args.output)
        print("Graph: undirected")
        print(f"Nodes: {graph.node_count()}")
        print(f"Edges: {graph.edge_count()}")
        if args.output is not None:
            print(f"Saved: {args.output}")
        return 0

    if args.command == "random-graph":
        graph = generate_random_graph(
            node_count=args.node_count,
            edge_count=args.edge_count,
            connected=args.connected,
            seed=args.seed,
        )
        print("Graph: undirected")
        print(f"Nodes: {graph.node_count()}")
        print(f"Edges: {graph.edge_count()}")
        for source, target, weight in graph.edges():
            print(f"Edge: {graph.node_label(source)} -- {graph.node_label(target)} ({weight:g})")
        if args.output is not None:
            save_pajek(graph, args.output)
            print(f"Saved: {args.output}")
        return 0

    graph = load_pajek(args.path)

    if args.command == "inspect-pajek":
        _print_graph_summary(graph)
        return 0

    if args.command == "connectivity":
        _print_graph_summary(graph)
        label = "weakly connected" if graph.directed else "connected"
        print(f"Connectivity: {label} = {is_connected(graph)}")
        return 0

    if args.command == "components":
        _print_graph_summary(graph)
        components = weakly_connected_components(graph) if graph.directed else connected_components(graph)
        component_kind = "Weak components" if graph.directed else "Components"
        print(f"{component_kind}: {len(components)}")
        for index, component in enumerate(components, start=1):
            labels = sorted(graph.node_label(node) for node in component)
            print(f"Component {index}: {', '.join(labels)}")
        return 0

    if args.command == "eulerian-check":
        _print_graph_summary(graph)
        print(f"Eulerian: {is_eulerian(graph)}")
        return 0

    if args.command == "cycle-check":
        _print_graph_summary(graph)
        acyclic = is_acyclic(graph)
        print(f"Acyclic: {acyclic}")
        print(f"Has cycle: {not acyclic}")
        return 0

    if args.command == "closeness-centrality":
        _print_graph_summary(graph)
        scores = closeness_centrality(graph, cost=_cost_function_from_mode(args.cost_mode))
        _print_centrality_scores(graph, scores, args.top, "Closeness centrality")
        return 0

    if args.command == "betweenness-centrality":
        _print_graph_summary(graph)
        scores = betweenness_centrality(graph, cost=_cost_function_from_mode(args.cost_mode))
        _print_centrality_scores(graph, scores, args.top, "Betweenness centrality")
        return 0

    if args.command == "recommend":
        _print_graph_summary(graph)
        recommendations = recommend_artists(graph, args.user_label, limit=args.limit)
        print(f"Recommendations for {args.user_label}: {len(recommendations)}")
        for index, recommendation in enumerate(recommendations, start=1):
            print(
                f"{index}. {recommendation.artist_label} | score={recommendation.score:.2f} | "
                f"supporting_users={recommendation.supporting_users}"
            )
        return 0

    raise ValueError(f"unsupported command: {args.command}")


def _print_graph_summary(graph: Graph) -> None:
    graph_type = "directed" if graph.directed else "undirected"
    print(f"Graph: {graph_type}")
    print(f"Nodes: {graph.node_count()}")
    print(f"Edges: {graph.edge_count()}")


def _cost_function_from_mode(mode: str):
    if mode == "weight":
        return None
    if mode == "inverse-weight":
        return lambda _source, _target, weight: 1.0 / weight
    raise ValueError(f"unsupported cost mode: {mode}")


def _print_centrality_scores(
    graph: Graph,
    scores: dict[object, float],
    top: int | None,
    title: str,
) -> None:
    ranked_nodes = sorted(scores, key=lambda node: (-scores[node], graph.node_label(node)))
    if top is not None:
        ranked_nodes = ranked_nodes[:top]

    print(title)
    for node in ranked_nodes:
        score = scores[node]
        display_score = "inf" if score == inf else f"{score:.6f}"
        print(f"{graph.node_label(node)}: {display_score}")


def _parse_args(argv: list[str]) -> argparse.Namespace:
    known_commands = {
        "inspect-pajek",
        "prepare-lastfm",
        "connectivity",
        "components",
        "eulerian-check",
        "cycle-check",
        "closeness-centrality",
        "betweenness-centrality",
        "random-graph",
        "recommend",
    }
    if argv and argv[0] not in known_commands and not argv[0].startswith("-"):
        parser = argparse.ArgumentParser(
            description="Load a Pajek graph file and print a short summary."
        )
        parser.add_argument("path", help="Path to a Pajek .net file")
        args = parser.parse_args(argv)
        args.command = "inspect-pajek"
        return args

    parser = argparse.ArgumentParser(
        description="Inspect Pajek graphs, prepare the Last.fm graph, and demonstrate the assignment features."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    inspect_parser = subparsers.add_parser(
        "inspect-pajek",
        help="Load a Pajek graph file and print a short summary.",
    )
    inspect_parser.add_argument("path", help="Path to a Pajek .net file")

    connectivity_parser = subparsers.add_parser(
        "connectivity",
        help="Check whether the graph is connected or weakly connected.",
    )
    connectivity_parser.add_argument("path", help="Path to a Pajek .net file")

    components_parser = subparsers.add_parser(
        "components",
        help="List graph components or weak components.",
    )
    components_parser.add_argument("path", help="Path to a Pajek .net file")

    eulerian_parser = subparsers.add_parser(
        "eulerian-check",
        help="Check whether the graph is Eulerian.",
    )
    eulerian_parser.add_argument("path", help="Path to a Pajek .net file")

    cycle_parser = subparsers.add_parser(
        "cycle-check",
        help="Check whether the graph contains a cycle.",
    )
    cycle_parser.add_argument("path", help="Path to a Pajek .net file")

    closeness_parser = subparsers.add_parser(
        "closeness-centrality",
        help="Print closeness centrality scores.",
    )
    closeness_parser.add_argument("path", help="Path to a Pajek .net file")
    closeness_parser.add_argument(
        "--top",
        type=int,
        help="Show only the highest-scoring nodes",
    )
    closeness_parser.add_argument(
        "--cost-mode",
        choices=("weight", "inverse-weight"),
        default="weight",
        help="Use raw weights or inverse weights as shortest-path cost",
    )

    betweenness_parser = subparsers.add_parser(
        "betweenness-centrality",
        help="Print betweenness centrality scores.",
    )
    betweenness_parser.add_argument("path", help="Path to a Pajek .net file")
    betweenness_parser.add_argument(
        "--top",
        type=int,
        help="Show only the highest-scoring nodes",
    )
    betweenness_parser.add_argument(
        "--cost-mode",
        choices=("weight", "inverse-weight"),
        default="weight",
        help="Use raw weights or inverse weights as shortest-path cost",
    )

    prepare_parser = subparsers.add_parser(
        "prepare-lastfm",
        help="Build the deterministic filtered Last.fm graph.",
    )
    prepare_parser.add_argument(
        "raw_directory",
        type=Path,
        help="Directory containing artists.dat and user_artists.dat",
    )
    prepare_parser.add_argument(
        "--output",
        type=Path,
        help="Optional Pajek .net output path for the prepared graph",
    )
    prepare_parser.add_argument(
        "--min-nodes",
        type=int,
        default=DEFAULT_MIN_NODES,
        help=f"Minimum node threshold (default: {DEFAULT_MIN_NODES})",
    )
    prepare_parser.add_argument(
        "--min-edges",
        type=int,
        default=DEFAULT_MIN_EDGES,
        help=f"Minimum edge threshold (default: {DEFAULT_MIN_EDGES})",
    )

    random_parser = subparsers.add_parser(
        "random-graph",
        help="Generate a simple random weighted graph.",
    )
    random_parser.add_argument("node_count", type=int, help="Number of nodes")
    random_parser.add_argument("edge_count", type=int, help="Number of edges")
    random_parser.add_argument(
        "--connected",
        action="store_true",
        help="Force the random graph to be connected",
    )
    random_parser.add_argument("--seed", type=int, help="Optional random seed")
    random_parser.add_argument(
        "--output",
        type=Path,
        help="Optional Pajek .net output path for the generated graph",
    )

    recommend_parser = subparsers.add_parser(
        "recommend",
        help="Recommend artists for a user in a prepared Last.fm graph.",
    )
    recommend_parser.add_argument("path", help="Path to a prepared Pajek .net file")
    recommend_parser.add_argument("user_label", help="User label such as user_2")
    recommend_parser.add_argument(
        "--limit",
        type=int,
        default=5,
        help="Maximum number of recommendations to print",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(main())
