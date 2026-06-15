from __future__ import annotations

from dataclasses import dataclass

from .graph import Graph, NodeId


@dataclass(frozen=True)
class ArtistRecommendation:
    artist_node: NodeId
    artist_label: str
    score: float
    supporting_users: int


def recommend_artists(
    graph: Graph,
    user_label: str,
    limit: int = 5,
) -> list[ArtistRecommendation]:
    if graph.directed:
        raise ValueError("recommendation requires an undirected Last.fm graph")
    if limit < 0:
        raise ValueError("limit must be non-negative")

    target_user = find_node_by_label(graph, user_label)
    if target_user is None:
        raise ValueError(f"user label not found: {user_label}")
    if not user_label.startswith("user_"):
        raise ValueError("recommendation requires a user label such as user_2")

    target_artists = graph.neighbors(target_user)
    candidate_scores: dict[NodeId, float] = {}
    candidate_support: dict[NodeId, set[NodeId]] = {}

    for artist_node, target_weight in target_artists.items():
        for similar_user, similar_weight in graph.neighbors(artist_node).items():
            if similar_user == target_user:
                continue

            similarity = min(target_weight, similar_weight)
            for candidate_artist, candidate_weight in graph.neighbors(similar_user).items():
                if candidate_artist in target_artists:
                    continue
                candidate_scores[candidate_artist] = candidate_scores.get(candidate_artist, 0.0) + (
                    similarity * candidate_weight
                )
                candidate_support.setdefault(candidate_artist, set()).add(similar_user)

    ranked_candidates = sorted(
        candidate_scores,
        key=lambda artist_node: (
            -candidate_scores[artist_node],
            -len(candidate_support[artist_node]),
            graph.node_label(artist_node),
        ),
    )

    return [
        ArtistRecommendation(
            artist_node=artist_node,
            artist_label=graph.node_label(artist_node),
            score=candidate_scores[artist_node],
            supporting_users=len(candidate_support[artist_node]),
        )
        for artist_node in ranked_candidates[:limit]
    ]


def find_node_by_label(graph: Graph, label: str) -> NodeId | None:
    for node in graph.nodes():
        if graph.node_label(node) == label:
            return node
    return None
