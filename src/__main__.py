from __future__ import annotations

import argparse

from .pajek import load_pajek


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Load a Pajek graph file and print a short summary."
    )
    parser.add_argument("path", help="Path to a Pajek .net file")
    args = parser.parse_args()

    graph = load_pajek(args.path)
    graph_type = "directed" if graph.directed else "undirected"
    print(f"Graph: {graph_type}")
    print(f"Nodes: {graph.node_count()}")
    print(f"Edges: {graph.edge_count()}")


if __name__ == "__main__":
    main()
