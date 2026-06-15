from __future__ import annotations

import shlex
from pathlib import Path

from .graph import Graph


def load_pajek(path: str | Path) -> Graph:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError("Empty Pajek file")

    line_index = 0
    while line_index < len(lines) and not lines[line_index].strip():
        line_index += 1

    if line_index == len(lines) or not lines[line_index].lower().startswith("*vertices"):
        raise ValueError("Pajek file must start with *Vertices")

    header_parts = lines[line_index].split()
    if len(header_parts) < 2:
        raise ValueError("*Vertices header must include a count")

    vertex_count = int(header_parts[1])
    line_index += 1

    graph = Graph(directed=False)
    for _ in range(vertex_count):
        if line_index >= len(lines):
            raise ValueError("Unexpected end of file while reading vertices")
        node_id, label = _parse_vertex_line(lines[line_index])
        graph.add_node(node_id, label)
        line_index += 1

    while line_index < len(lines) and not lines[line_index].strip():
        line_index += 1

    if line_index == len(lines):
        return graph

    section = lines[line_index].strip().lower()
    if section == "*edges":
        graph.directed = False
    elif section == "*arcs":
        graph.directed = True
    else:
        raise ValueError("Expected *Edges or *Arcs section")
    line_index += 1

    for raw_line in lines[line_index:]:
        stripped = raw_line.strip()
        if not stripped:
            continue
        source, target, weight = _parse_edge_line(stripped)
        graph.add_edge(source, target, weight)

    return graph


def save_pajek(graph: Graph, path: str | Path) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    node_ids = list(graph.nodes())
    index_by_node = {node_id: index for index, node_id in enumerate(node_ids, start=1)}

    lines = [f"*Vertices {len(node_ids)}"]
    for node_id in node_ids:
        label = graph.node_label(node_id).replace('"', r'\"')
        lines.append(f'{index_by_node[node_id]} "{label}"')

    lines.append("*Arcs" if graph.directed else "*Edges")
    for source, target, weight in graph.edges():
        lines.append(
            f"{index_by_node[source]} {index_by_node[target]} {_format_weight(weight)}"
        )

    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _parse_vertex_line(line: str) -> tuple[int, str]:
    parts = shlex.split(line)
    if len(parts) < 2:
        raise ValueError(f"Invalid vertex line: {line}")
    return int(parts[0]), parts[1]


def _parse_edge_line(line: str) -> tuple[int, int, float]:
    parts = line.split()
    if len(parts) < 2:
        raise ValueError(f"Invalid edge line: {line}")
    weight = 1.0 if len(parts) < 3 else float(parts[2])
    return int(parts[0]), int(parts[1]), weight


def _format_weight(weight: float) -> str:
    return str(int(weight)) if float(weight).is_integer() else str(weight)
