import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.__main__ import main
from src.graph import Graph
from src.pajek import save_pajek


ROOT = Path(__file__).resolve().parents[1]
DIRECTED_SAMPLE_PATH = ROOT / "data" / "sample" / "directed_weak_components.net"


class CliTestCase(unittest.TestCase):
    def test_inspect_command_accepts_plain_path_argument(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            exit_code = main([str(DIRECTED_SAMPLE_PATH)])

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            buffer.getvalue().splitlines(),
            ["Graph: directed", "Nodes: 5", "Edges: 3"],
        )

    def test_components_command_reports_weak_components_for_directed_graph(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            exit_code = main(["components", str(DIRECTED_SAMPLE_PATH)])

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            buffer.getvalue().splitlines(),
            [
                "Graph: directed",
                "Nodes: 5",
                "Edges: 3",
                "Weak components: 2",
                "Component 1: A, B, C",
                "Component 2: D, E",
            ],
        )

    def test_connectivity_command_reports_directed_graph_as_weakly_disconnected(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            exit_code = main(["connectivity", str(DIRECTED_SAMPLE_PATH)])

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            buffer.getvalue().splitlines(),
            [
                "Graph: directed",
                "Nodes: 5",
                "Edges: 3",
                "Connectivity: weakly connected = False",
            ],
        )

    def test_eulerian_cycle_and_betweenness_commands_report_expected_values(self) -> None:
        graph = Graph()
        graph.add_node("a", "A")
        graph.add_node("b", "B")
        graph.add_node("c", "C")
        graph.add_edge("a", "b", 1)
        graph.add_edge("b", "c", 1)

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "path.net"
            save_pajek(graph, path)

            eulerian_output = io.StringIO()
            with redirect_stdout(eulerian_output):
                eulerian_exit_code = main(["eulerian-check", str(path)])

            cycle_output = io.StringIO()
            with redirect_stdout(cycle_output):
                cycle_exit_code = main(["cycle-check", str(path)])

            betweenness_output = io.StringIO()
            with redirect_stdout(betweenness_output):
                betweenness_exit_code = main(["betweenness-centrality", str(path), "--top", "1"])

        self.assertEqual(eulerian_exit_code, 0)
        self.assertEqual(
            eulerian_output.getvalue().splitlines(),
            ["Graph: undirected", "Nodes: 3", "Edges: 2", "Eulerian: False"],
        )

        self.assertEqual(cycle_exit_code, 0)
        self.assertEqual(
            cycle_output.getvalue().splitlines(),
            [
                "Graph: undirected",
                "Nodes: 3",
                "Edges: 2",
                "Acyclic: True",
                "Has cycle: False",
            ],
        )

        self.assertEqual(betweenness_exit_code, 0)
        self.assertEqual(
            betweenness_output.getvalue().splitlines(),
            [
                "Graph: undirected",
                "Nodes: 3",
                "Edges: 2",
                "Betweenness centrality",
                "B: 1.000000",
            ],
        )

    def test_closeness_command_supports_inverse_weight_cost(self) -> None:
        graph = Graph()
        graph.add_node("user:1", "user_1")
        graph.add_node("artist:10", "Artist A")
        graph.add_node("artist:20", "Artist B")
        graph.add_edge("user:1", "artist:10", 4)
        graph.add_edge("artist:10", "artist:20", 2)

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "centrality.net"
            save_pajek(graph, path)

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                exit_code = main(
                    [
                        "closeness-centrality",
                        str(path),
                        "--cost-mode",
                        "inverse-weight",
                        "--top",
                        "2",
                    ]
                )

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            buffer.getvalue().splitlines(),
            [
                "Graph: undirected",
                "Nodes: 3",
                "Edges: 2",
                "Closeness centrality",
                "Artist A: 2.666667",
                "user_1: 2.000000",
            ],
        )

    def test_random_graph_command_prints_and_saves_graph(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "random.net"

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                exit_code = main(
                    [
                        "random-graph",
                        "4",
                        "3",
                        "--connected",
                        "--seed",
                        "5",
                        "--output",
                        str(path),
                    ]
                )

            lines = buffer.getvalue().splitlines()
            saved_exists = path.exists()

        self.assertEqual(exit_code, 0)
        self.assertEqual(lines[:3], ["Graph: undirected", "Nodes: 4", "Edges: 3"])
        self.assertTrue(any(line.startswith("Edge: node_") for line in lines[3:-1]))
        self.assertEqual(lines[-1], f"Saved: {path}")
        self.assertTrue(saved_exists)

    def test_recommend_command_prints_ranked_artists(self) -> None:
        graph = Graph()
        graph.add_node("user:1", "user_1")
        graph.add_node("user:2", "user_2")
        graph.add_node("artist:10", "Artist A")
        graph.add_node("artist:20", "Artist B")
        graph.add_node("artist:30", "Artist C")
        graph.add_edge("user:1", "artist:10", 5)
        graph.add_edge("user:2", "artist:10", 4)
        graph.add_edge("user:2", "artist:30", 6)

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "prepared.net"
            save_pajek(graph, path)

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                exit_code = main(["recommend", str(path), "user_1", "--limit", "2"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            buffer.getvalue().splitlines(),
            [
                "Graph: undirected",
                "Nodes: 5",
                "Edges: 3",
                "Recommendations for user_1: 1",
                "1. Artist C | score=24.00 | supporting_users=1",
            ],
        )


if __name__ == "__main__":
    unittest.main()
