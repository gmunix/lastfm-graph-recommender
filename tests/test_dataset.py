import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.__main__ import main
from src.dataset import (
    ArtistRecord,
    UserArtistRecord,
    build_filtered_lastfm_graph,
    parse_artists,
    parse_user_artists,
    rank_users_by_total_weight,
    select_users_for_filtered_graph,
)


class DatasetTestCase(unittest.TestCase):
    def test_parse_artists_and_user_artists(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            raw_dir = Path(temp_dir)
            (raw_dir / "artists.dat").write_text(
                "id\tname\turl\tpictureURL\n"
                "10\tArtist A\thttp://a\thttp://img-a\n"
                "20\tArtist B\thttp://b\thttp://img-b\n",
                encoding="utf-8",
            )
            (raw_dir / "user_artists.dat").write_text(
                "userID\tartistID\tweight\n"
                "1\t10\t7\n"
                "2\t20\t3\n",
                encoding="utf-8",
            )

            artists = parse_artists(raw_dir / "artists.dat")
            listens = parse_user_artists(raw_dir / "user_artists.dat")

        self.assertEqual(artists[10], ArtistRecord(artist_id=10, name="Artist A"))
        self.assertEqual(listens[0], UserArtistRecord(user_id=1, artist_id=10, weight=7))
        self.assertEqual(listens[1], UserArtistRecord(user_id=2, artist_id=20, weight=3))

    def test_rank_and_filter_users_deterministically(self) -> None:
        listens = [
            UserArtistRecord(user_id=2, artist_id=20, weight=5),
            UserArtistRecord(user_id=1, artist_id=10, weight=3),
            UserArtistRecord(user_id=1, artist_id=20, weight=2),
            UserArtistRecord(user_id=3, artist_id=30, weight=4),
        ]

        ranked_users = rank_users_by_total_weight(listens)
        selected_users = select_users_for_filtered_graph(
            listens,
            min_nodes=4,
            min_edges=2,
        )

        self.assertEqual(ranked_users, [1, 2, 3])
        self.assertEqual(selected_users, [1, 2])

    def test_build_filtered_graph_includes_adjacent_artists(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            raw_dir = Path(temp_dir)
            (raw_dir / "artists.dat").write_text(
                "id\tname\turl\tpictureURL\n"
                "10\tArtist A\thttp://a\thttp://img-a\n"
                "20\tArtist B\thttp://b\thttp://img-b\n"
                "30\tArtist C\thttp://c\thttp://img-c\n"
                "40\tArtist D\thttp://d\thttp://img-d\n",
                encoding="utf-8",
            )
            (raw_dir / "user_artists.dat").write_text(
                "userID\tartistID\tweight\n"
                "3\t40\t10\n"
                "1\t10\t5\n"
                "1\t20\t4\n"
                "2\t20\t3\n"
                "2\t30\t2\n",
                encoding="utf-8",
            )

            graph = build_filtered_lastfm_graph(raw_dir, min_nodes=5, min_edges=4)

        self.assertFalse(graph.directed)
        self.assertEqual(graph.node_count(), 7)
        self.assertEqual(graph.edge_count(), 5)
        self.assertEqual(graph.node_label("user:3"), "user_3")
        self.assertEqual(graph.node_label("artist:20"), "Artist B")
        self.assertEqual(graph.edge_weight("user:2", "artist:30"), 2)

    def test_prepare_lastfm_cli_prints_summary(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            raw_dir = Path(temp_dir)
            (raw_dir / "artists.dat").write_text(
                "id\tname\turl\tpictureURL\n"
                "10\tArtist A\thttp://a\thttp://img-a\n"
                "20\tArtist B\thttp://b\thttp://img-b\n",
                encoding="utf-8",
            )
            (raw_dir / "user_artists.dat").write_text(
                "userID\tartistID\tweight\n"
                "1\t10\t7\n"
                "2\t20\t3\n",
                encoding="utf-8",
            )

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                main([
                    "prepare-lastfm",
                    str(raw_dir),
                    "--min-nodes",
                    "4",
                    "--min-edges",
                    "2",
                ])

        self.assertEqual(
            buffer.getvalue().splitlines(),
            ["Graph: undirected", "Nodes: 4", "Edges: 2"],
        )


if __name__ == "__main__":
    unittest.main()
