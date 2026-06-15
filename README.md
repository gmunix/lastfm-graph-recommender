This program builds and inspects weighted graphs in Pajek format, prepares a filtered Last.fm graph, generates simple random graphs, runs core graph analyses, and demonstrates artist recommendation over the prepared Last.fm graph.

Understand it by starting with `src/graph.py` for the graph structure, `src/pajek.py` for Pajek input and output, `src/algorithms.py` for connectivity, cycle, Eulerian, and centrality routines, `src/dataset.py` for Last.fm preparation, `src/random_graph.py` for random graph generation, and `src/recommender.py` for the recommendation flow.

Inspect a Pajek graph with `python3 -m src caminho/do/arquivo.net` or `python3 -m src inspect-pajek caminho/do/arquivo.net`.

To use the real Last.fm dataset, place the extracted HetRec files in `data/raw/hetrec2011-lastfm-2k/` so that `artists.dat` and `user_artists.dat` are available there.

Prepare the deterministic Last.fm graph with `python3 -m src prepare-lastfm data/raw/hetrec2011-lastfm-2k --output data/prepared/lastfm.net`.

For a fast presentation/demo without preparing the full dataset, use the committed sample graphs in `data/sample/`, especially `data/sample/directed_weak_components.net` for directed weak components and `data/sample/lastfm_demo.net` for centrality and recommendation commands.

Check connectivity with `python3 -m src connectivity caminho/do/arquivo.net` and list components with `python3 -m src components caminho/do/arquivo.net`.

Check Eulerian and cycle behavior with `python3 -m src eulerian-check caminho/do/arquivo.net` and `python3 -m src cycle-check caminho/do/arquivo.net`.

Print weighted centrality scores with `python3 -m src closeness-centrality caminho/do/arquivo.net --top 10 --cost-mode inverse-weight` and `python3 -m src betweenness-centrality caminho/do/arquivo.net --top 10 --cost-mode inverse-weight`.

For quicker live demos, run those centrality commands on `data/sample/lastfm_demo.net` instead of the full prepared graph.

Generate a random weighted graph with `python3 -m src random-graph 8 10 --connected --seed 7 --output data/sample/random.net`.

Run the recommendation demo on a prepared Last.fm graph with `python3 -m src recommend data/prepared/lastfm.net user_2 --limit 5` or on the committed sample with `python3 -m src recommend data/sample/lastfm_demo.net user_757 --limit 5`.

Run the tests with `python3 -m unittest discover -s tests`.
