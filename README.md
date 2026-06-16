# Last.fm Graph Recommender

Python project for building and analyzing weighted graphs in Pajek format, with a Last.fm music recommendation use case.

The project models users and artists as a weighted bipartite graph. Users are connected to the artists they listened to, and each edge weight represents the listening count from the HetRec 2011 Last.fm dataset.

## Features

- Load and save graphs in Pajek `.net` format.
- Support undirected graphs with `*Edges` and directed graphs with `*Arcs`.
- Build a filtered Last.fm graph with at least `5,000` nodes and `20,000` edges.
- Check connectivity and connected components.
- Check weak components for directed graphs.
- Check whether a graph is Eulerian.
- Check whether a graph is acyclic.
- Compute closeness centrality.
- Compute betweenness centrality.
- Generate random weighted graphs.
- Recommend artists from shared user-artist listening patterns.

## Dataset

This project uses the HetRec 2011 Last.fm dataset.

Expected raw files:

- `artists.dat`
- `user_artists.dat`

Place the extracted dataset files in:

```bash
data/raw/hetrec2011-lastfm-2k/
```

The default Last.fm preparation command builds a deterministic filtered graph. With the current dataset, the prepared graph has `6048` nodes and `20042` edges.

## Project Structure

```text
src/
  graph.py          Generic graph structure
  pajek.py          Pajek load/save helpers
  dataset.py        HetRec Last.fm parsing and graph preparation
  algorithms.py     Connectivity, cycle, Eulerian, and centrality algorithms
  random_graph.py   Random weighted graph generation
  recommender.py    Artist recommendation logic
  __main__.py       Command-line interface

data/sample/
  directed_weak_components.net  Small directed graph sample
  lastfm_demo.net               Small Last.fm graph sample

tests/
  Unit tests for graph behavior, Pajek IO, algorithms, CLI, and recommendation
```

## Usage

Run commands from the project root.

Inspect a Pajek graph:

```bash
python3 -m src inspect-pajek data/sample/lastfm_demo.net
```

Prepare the Last.fm graph from the raw dataset:

```bash
python3 -m src prepare-lastfm data/raw/hetrec2011-lastfm-2k --output data/prepared/lastfm.net
```

Check connectivity:

```bash
python3 -m src connectivity data/sample/lastfm_demo.net
```

List components:

```bash
python3 -m src components data/sample/directed_weak_components.net
```

Check Eulerian behavior:

```bash
python3 -m src eulerian-check data/sample/lastfm_demo.net
```

Check cycle behavior:

```bash
python3 -m src cycle-check data/sample/lastfm_demo.net
```

Compute closeness centrality:

```bash
python3 -m src closeness-centrality data/sample/lastfm_demo.net --cost-mode inverse-weight --top 10
```

Compute betweenness centrality:

```bash
python3 -m src betweenness-centrality data/sample/lastfm_demo.net --cost-mode inverse-weight --top 10
```

Generate a random connected graph:

```bash
python3 -m src random-graph 8 10 --connected --seed 7 --output data/sample/random.net
```

Recommend artists:

```bash
python3 -m src recommend data/sample/lastfm_demo.net user_757 --limit 5
```

## Edge Cost Modes

Centrality commands support two cost modes:

- `weight`: use the stored edge weight as the shortest-path cost.
- `inverse-weight`: use `1 / weight`, so stronger listening relations become shorter paths.

For the Last.fm graph, `inverse-weight` is usually the most meaningful option.

## Tests

Run the full test suite with:

```bash
python3 -m unittest discover -s tests
```

## Notes

- The implementation uses only the Python standard library.
- No external graph framework is used.
- Exact centrality on the full prepared graph can be slow. The sample graph in `data/sample/lastfm_demo.net` is included for quick checks and demos.
