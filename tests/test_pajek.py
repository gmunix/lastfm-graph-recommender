import tempfile
import unittest
from pathlib import Path

from src.graph import Graph
from src.pajek import load_pajek, save_pajek


class PajekTestCase(unittest.TestCase):
    def test_undirected_round_trip(self) -> None:
        graph = Graph()
        graph.add_node("u", "User")
        graph.add_node("v", "Artist")
        graph.add_edge("u", "v", 4.5)

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "graph.net"
            save_pajek(graph, path)
            loaded = load_pajek(path)

        self.assertFalse(loaded.directed)
        self.assertEqual(loaded.node_count(), 2)
        self.assertEqual(loaded.edge_count(), 1)
        self.assertEqual(loaded.node_label(1), "User")
        self.assertEqual(loaded.node_label(2), "Artist")
        self.assertEqual(loaded.edge_weight(1, 2), 4.5)

    def test_loads_directed_arcs(self) -> None:
        content = """*Vertices 2
1 \"A\"
2 \"B\"
*Arcs
1 2 7
"""

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "directed.net"
            path.write_text(content, encoding="utf-8")
            graph = load_pajek(path)

        self.assertTrue(graph.directed)
        self.assertEqual(graph.edge_count(), 1)
        self.assertEqual(graph.edge_weight(1, 2), 7.0)
        self.assertNotIn(1, graph.neighbors(2))

    def test_save_creates_parent_directories(self) -> None:
        graph = Graph()
        graph.add_edge("u", "v", 2)

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "nested" / "graph.net"
            save_pajek(graph, path)

            self.assertTrue(path.exists())
            loaded = load_pajek(path)

        self.assertEqual(loaded.edge_count(), 1)


if __name__ == "__main__":
    unittest.main()
