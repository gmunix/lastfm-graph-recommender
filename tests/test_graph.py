import unittest

from src.graph import Graph


class GraphTestCase(unittest.TestCase):
    def test_undirected_graph_preserves_labels_and_weights(self) -> None:
        graph = Graph()
        graph.add_node("alice", "Alice")
        graph.add_node("bob", "Bob")
        graph.add_edge("alice", "bob", 2.5)

        self.assertEqual(graph.node_label("alice"), "Alice")
        self.assertEqual(graph.node_count(), 2)
        self.assertEqual(graph.edge_count(), 1)
        self.assertEqual(graph.edge_weight("alice", "bob"), 2.5)
        self.assertEqual(graph.edge_weight("bob", "alice"), 2.5)

    def test_directed_graph_keeps_edge_direction(self) -> None:
        graph = Graph(directed=True)
        graph.add_edge(1, 2, 3.0)

        self.assertEqual(graph.edge_count(), 1)
        self.assertEqual(graph.edge_weight(1, 2), 3.0)
        self.assertNotIn(1, graph.neighbors(2))

    def test_neighbors_are_read_only(self) -> None:
        graph = Graph()
        graph.add_edge("alice", "bob", 2.5)

        with self.assertRaises(TypeError):
            graph.neighbors("alice")["carol"] = 1.0


if __name__ == "__main__":
    unittest.main()
