import unittest

from src.algorithms import is_connected
from src.random_graph import generate_random_graph


class RandomGraphTestCase(unittest.TestCase):
    def test_generation_is_deterministic_with_seed(self) -> None:
        first = generate_random_graph(5, 4, connected=False, seed=7)
        second = generate_random_graph(5, 4, connected=False, seed=7)

        self.assertEqual(
            first.edges(),
            second.edges(),
        )
        self.assertEqual(
            [first.node_label(node) for node in first.nodes()],
            [second.node_label(node) for node in second.nodes()],
        )

    def test_connected_generation_respects_requested_shape(self) -> None:
        graph = generate_random_graph(6, 5, connected=True, seed=3)

        self.assertEqual(graph.node_count(), 6)
        self.assertEqual(graph.edge_count(), 5)
        self.assertTrue(is_connected(graph))

    def test_invalid_edge_counts_raise_errors(self) -> None:
        with self.assertRaises(ValueError):
            generate_random_graph(4, 7, connected=False)

        with self.assertRaises(ValueError):
            generate_random_graph(4, 2, connected=True)


if __name__ == "__main__":
    unittest.main()
