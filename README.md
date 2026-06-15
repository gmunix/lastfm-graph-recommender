This program loads, saves, and inspects weighted graphs in Pajek format.

Understand it by starting with `src/graph.py` for the generic graph structure, `src/pajek.py` for the Pajek reader and writer, and `src/dataset.py` for the Last.fm dataset preparation.

Inspect a Pajek graph with `python -m src caminho/do/arquivo.net`.

Prepare the deterministic Last.fm graph with `python -m src prepare-lastfm data/raw/hetrec2011-lastfm-2k --output data/prepared/lastfm.net`.

Run the tests with `python -m unittest discover -s tests`.
