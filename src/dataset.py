from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .graph import Graph


DEFAULT_MIN_NODES = 5000
DEFAULT_MIN_EDGES = 20000


@dataclass(frozen=True)
class ArtistRecord:
    artist_id: int
    name: str


@dataclass(frozen=True)
class UserArtistRecord:
    user_id: int
    artist_id: int
    weight: int


def parse_artists(path: str | Path) -> dict[int, ArtistRecord]:
    artists: dict[int, ArtistRecord] = {}
    for row in _read_tabular_file(path):
        artist_id = int(row["id"])
        artists[artist_id] = ArtistRecord(artist_id=artist_id, name=row["name"])
    return artists


def parse_user_artists(path: str | Path) -> list[UserArtistRecord]:
    listens: list[UserArtistRecord] = []
    for row in _read_tabular_file(path):
        listens.append(
            UserArtistRecord(
                user_id=int(row["userID"]),
                artist_id=int(row["artistID"]),
                weight=int(row["weight"]),
            )
        )
    return listens


def load_hetrec_lastfm(
    raw_directory: str | Path,
) -> tuple[dict[int, ArtistRecord], list[UserArtistRecord]]:
    raw_path = Path(raw_directory)
    return (
        parse_artists(raw_path / "artists.dat"),
        parse_user_artists(raw_path / "user_artists.dat"),
    )


def rank_users_by_total_weight(listens: Iterable[UserArtistRecord]) -> list[int]:
    totals_by_user: dict[int, int] = {}
    for listen in listens:
        totals_by_user[listen.user_id] = totals_by_user.get(listen.user_id, 0) + listen.weight
    return sorted(totals_by_user, key=lambda user_id: (-totals_by_user[user_id], user_id))


def select_users_for_filtered_graph(
    listens: Iterable[UserArtistRecord],
    min_nodes: int = DEFAULT_MIN_NODES,
    min_edges: int = DEFAULT_MIN_EDGES,
) -> list[int]:
    listens_list = list(listens)
    listens_by_user: dict[int, list[UserArtistRecord]] = {}
    for listen in listens_list:
        listens_by_user.setdefault(listen.user_id, []).append(listen)

    selected_users: list[int] = []
    selected_artists: set[int] = set()
    edge_count = 0

    for user_id in rank_users_by_total_weight(listens_list):
        selected_users.append(user_id)

        artist_ids_for_user: set[int] = set()
        for listen in listens_by_user[user_id]:
            artist_ids_for_user.add(listen.artist_id)
            selected_artists.add(listen.artist_id)

        edge_count += len(artist_ids_for_user)
        node_count = len(selected_users) + len(selected_artists)
        if node_count >= min_nodes and edge_count >= min_edges:
            break

    return selected_users


def build_lastfm_graph(
    listens: Iterable[UserArtistRecord],
    artists: dict[int, ArtistRecord],
) -> Graph:
    graph = Graph(directed=False)
    for listen in listens:
        user_node_id = f"user:{listen.user_id}"
        artist_node_id = f"artist:{listen.artist_id}"
        artist_name = artists.get(listen.artist_id)

        graph.add_node(user_node_id, f"user_{listen.user_id}")
        graph.add_node(
            artist_node_id,
            artist_name.name if artist_name is not None else f"artist_{listen.artist_id}",
        )
        graph.add_edge(user_node_id, artist_node_id, listen.weight)

    return graph


def build_filtered_lastfm_graph(
    raw_directory: str | Path,
    min_nodes: int = DEFAULT_MIN_NODES,
    min_edges: int = DEFAULT_MIN_EDGES,
) -> Graph:
    artists, listens = load_hetrec_lastfm(raw_directory)
    selected_users = set(
        select_users_for_filtered_graph(
            listens,
            min_nodes=min_nodes,
            min_edges=min_edges,
        )
    )
    filtered_listens = [listen for listen in listens if listen.user_id in selected_users]
    return build_lastfm_graph(filtered_listens, artists)


def _read_tabular_file(path: str | Path) -> list[dict[str, str]]:
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames is None:
            raise ValueError(f"Missing header row in {file_path}")
        rows = list(reader)

    return rows
