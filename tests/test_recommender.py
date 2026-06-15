import unittest

from src.graph import Graph
from src.recommender import recommend_artists


class RecommenderTestCase(unittest.TestCase):
    def test_recommend_artists_uses_neighboring_users(self) -> None:
        graph = Graph()
        graph.add_node("user:1", "user_1")
        graph.add_node("user:2", "user_2")
        graph.add_node("user:3", "user_3")
        graph.add_node("artist:10", "Artist A")
        graph.add_node("artist:20", "Artist B")
        graph.add_node("artist:30", "Artist C")
        graph.add_node("artist:40", "Artist D")
        graph.add_edge("user:1", "artist:10", 5)
        graph.add_edge("user:1", "artist:20", 3)
        graph.add_edge("user:2", "artist:10", 4)
        graph.add_edge("user:2", "artist:30", 6)
        graph.add_edge("user:3", "artist:20", 2)
        graph.add_edge("user:3", "artist:40", 7)

        recommendations = recommend_artists(graph, "user_1", limit=2)

        self.assertEqual([item.artist_label for item in recommendations], ["Artist C", "Artist D"])
        self.assertEqual(recommendations[0].supporting_users, 1)
        self.assertGreater(recommendations[0].score, recommendations[1].score)

    def test_recommend_artists_validates_graph_and_user(self) -> None:
        directed_graph = Graph(directed=True)
        directed_graph.add_node("user:1", "user_1")

        with self.assertRaises(ValueError):
            recommend_artists(directed_graph, "user_1")

        undirected_graph = Graph()
        undirected_graph.add_node("artist:10", "Artist A")

        with self.assertRaises(ValueError):
            recommend_artists(undirected_graph, "user_9")


if __name__ == "__main__":
    unittest.main()
