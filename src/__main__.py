from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .dataset import DEFAULT_MIN_EDGES, DEFAULT_MIN_NODES, build_filtered_lastfm_graph
from .pajek import load_pajek
from .pajek import save_pajek


def main(argv: list[str] | None = None) -> None:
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
        return

    graph = load_pajek(args.path)
    graph_type = "directed" if graph.directed else "undirected"
    print(f"Graph: {graph_type}")
    print(f"Nodes: {graph.node_count()}")
    print(f"Edges: {graph.edge_count()}")


def _parse_args(argv: list[str]) -> argparse.Namespace:
    if argv and argv[0] not in {"inspect-pajek", "prepare-lastfm"} and not argv[0].startswith("-"):
        parser = argparse.ArgumentParser(
            description="Load a Pajek graph file and print a short summary."
        )
        parser.add_argument("path", help="Path to a Pajek .net file")
        args = parser.parse_args(argv)
        args.command = "inspect-pajek"
        return args

    parser = argparse.ArgumentParser(description="Inspect Pajek files or prepare the Last.fm graph.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    inspect_parser = subparsers.add_parser(
        "inspect-pajek",
        help="Load a Pajek graph file and print a short summary.",
    )
    inspect_parser.add_argument("path", help="Path to a Pajek .net file")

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
    return parser.parse_args(argv)


if __name__ == "__main__":
    main()
