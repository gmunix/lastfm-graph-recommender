import unittest

from src.algorithms import (
    betweenness_centrality,
    closeness_centrality,
    connected_components,
    is_acyclic,
    is_connected,
    is_eulerian,
    weakly_connected_components,
)
from src.graph import Graph


class AlgorithmsTestCase(unittest.TestCase):
    def test_connected_components_for_undirected_graph(self) -> None:
        graph = Graph()
        graph.add_edge("a", "b")
        graph.add_edge("c", "d")
        graph.add_node("e")

        self.assertFalse(is_connected(graph))
        self.assertEqual(
            connected_components(graph),
            [{"a", "b"}, {"c", "d"}, {"e"}],
        )

    def test_weakly_connected_components_for_directed_graph(self) -> None:
        graph = Graph(directed=True)
        graph.add_edge("a", "b")
        graph.add_edge("c", "b")
        graph.add_edge("d", "e")

        self.assertFalse(is_connected(graph))
        self.assertEqual(
            weakly_connected_components(graph),
            [{"a", "b", "c"}, {"d", "e"}],
        )

    def test_connected_components_rejects_directed_graph(self) -> None:
        graph = Graph(directed=True)
        graph.add_edge(1, 2)

        with self.assertRaises(ValueError):
            connected_components(graph)

    def test_is_eulerian_for_undirected_graphs(self) -> None:
        cycle = Graph()
        cycle.add_edge("a", "b")
        cycle.add_edge("b", "c")
        cycle.add_edge("c", "a")

        path = Graph()
        path.add_edge("a", "b")
        path.add_edge("b", "c")

        self.assertTrue(is_eulerian(cycle))
        self.assertFalse(is_eulerian(path))

    def test_is_eulerian_for_directed_graphs(self) -> None:
        cycle = Graph(directed=True)
        cycle.add_edge("a", "b")
        cycle.add_edge("b", "c")
        cycle.add_edge("c", "a")

        imbalanced = Graph(directed=True)
        imbalanced.add_edge("a", "b")
        imbalanced.add_edge("b", "c")

        self.assertTrue(is_eulerian(cycle))
        self.assertFalse(is_eulerian(imbalanced))

    def test_is_acyclic_for_undirected_and_directed_graphs(self) -> None:
        tree = Graph()
        tree.add_edge("a", "b")
        tree.add_edge("b", "c")

        triangle = Graph()
        triangle.add_edge("a", "b")
        triangle.add_edge("b", "c")
        triangle.add_edge("c", "a")

        dag = Graph(directed=True)
        dag.add_edge("a", "b")
        dag.add_edge("b", "c")

        directed_cycle = Graph(directed=True)
        directed_cycle.add_edge("a", "b")
        directed_cycle.add_edge("b", "c")
        directed_cycle.add_edge("c", "a")

        self.assertTrue(is_acyclic(tree))
        self.assertFalse(is_acyclic(triangle))
        self.assertTrue(is_acyclic(dag))
        self.assertFalse(is_acyclic(directed_cycle))

    def test_closeness_centrality_uses_weighted_shortest_paths(self) -> None:
        graph = Graph()
        graph.add_edge("a", "b", 2.0)
        graph.add_edge("b", "c", 1.0)

        default_scores = closeness_centrality(graph)
        inverse_weight_scores = closeness_centrality(
            graph,
            cost=lambda _source, _target, weight: 1.0 / weight,
        )

        self.assertAlmostEqual(default_scores["a"], 0.4)
        self.assertAlmostEqual(default_scores["b"], 2.0 / 3.0)
        self.assertAlmostEqual(default_scores["c"], 0.5)
        self.assertAlmostEqual(inverse_weight_scores["a"], 1.0)
        self.assertAlmostEqual(inverse_weight_scores["b"], 4.0 / 3.0)
        self.assertAlmostEqual(inverse_weight_scores["c"], 0.8)

    def test_betweenness_centrality_matches_path_graph(self) -> None:
        graph = Graph()
        graph.add_edge("a", "b")
        graph.add_edge("b", "c")

        scores = betweenness_centrality(graph)

        self.assertAlmostEqual(scores["a"], 0.0)
        self.assertAlmostEqual(scores["b"], 1.0)
        self.assertAlmostEqual(scores["c"], 0.0)

    def test_betweenness_centrality_accepts_custom_cost_function(self) -> None:
        graph = Graph()
        graph.add_edge("a", "b", 1.0)
        graph.add_edge("b", "c", 1.0)
        graph.add_edge("a", "c", 10.0)

        default_scores = betweenness_centrality(graph)
        inverse_weight_scores = betweenness_centrality(
            graph,
            cost=lambda _source, _target, weight: 1.0 / weight,
        )

        self.assertAlmostEqual(default_scores["b"], 1.0)
        self.assertAlmostEqual(inverse_weight_scores["b"], 0.0)

    def test_positive_edge_costs_are_required(self) -> None:
        graph = Graph()
        graph.add_edge("a", "b", 0.0)

        with self.assertRaises(ValueError):
            closeness_centrality(graph)


if __name__ == "__main__":
    unittest.main()
