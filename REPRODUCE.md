# Reproducing the analysis and maps

CP101 Group 11 final project (Track B), MTC Project 5: Transit Fiscal Cliff.
We estimate how many jobs people can reach by BART before and after the planned 2027 service cuts, and look at who is affected. Study area: Alameda, Contra Costa, San Francisco, San Mateo and Santa Clara counties.

## Repository layout

```
analysis/
  data_download.py   downloads the raw data into data/raw
  pipeline.py        midterm cleaning, spatial joins and catchment jobs (250 / 500 / 1000 m)
  make_charts.py     draws the ranked bar chart of station job losses
notebooks/
  data_exploration_processing_final.ipynb  full pipeline: catchments, routing, service-cut scenarios
  visualizations_final.ipynb               accessibility results, maps, regression figures
  data_processing.ipynb                    midterm catchment analysis
data/raw/            downloaded inputs (not committed)
data/processed/      outputs written by the notebooks (not committed, except the midterm files)
visualizations/      charts, figures/ (regression scatter plots) and maps/ (the HTML maps on the site)
docs/                midterm report
README.md            the web page (GitHub Pages renders it)
```

The older versions of the two notebooks (`data_exploration_processing_2.ipynb` and `visualizations.ipynb`) are kept for reference only. Use the `_final` notebooks.

Functions live in two places: the midterm functions are in `analysis/pipeline.py`, and the functions for the full analysis are defined in clearly labelled sections of the two `_final` notebooks (for example `assign_block_groups_to_catchment`, `route_all_pairs`, `calculate_od_accessibility`, `create_station_accessibility_map`).

## Setup

1. Python 3.12 and a Java runtime (r5py needs Java 21 or newer).
2. Create the environment and install the packages:
   ```
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Copy `env.example` to `.env` and fill in your keys:
   ```
   CENSUS_API_KEY=your_key_here
   CARTO_DB_API_KEY=your_key_here
   ```
   The Census key is free at https://api.census.gov/data/key_signup.html.

## Reproduce

Run from the repo root, in this order:

1. `python analysis/data_download.py` downloads TIGER tracts and block groups, LODES, the block group population centroids, BART GTFS and the Northern California OpenStreetMap extract (a large file; allow several minutes).
2. Run `notebooks/data_exploration_processing_final.ipynb` with Restart & Run All. It downloads ACS data with your Census key, builds the walk and drive networks, routes with r5py, and writes its outputs to `data/processed/`. This step is slow because of the routing.
3. Run `notebooks/visualizations_final.ipynb` with Restart & Run All. It reads `data/processed/` and writes the maps to `visualizations/maps/` and the regression figures to `visualizations/figures/`.
4. `python analysis/make_charts.py` reads the station results out of `visualizations/maps/station_job_access_by_cutoff.html` and writes `visualizations/chart_top_station_losses.png`.

`data/processed/` is gitignored, so step 2 must run before step 3.

`notebooks/data_processing.ipynb` and `analysis/pipeline.py` are the midterm catchment analysis (250, 500 and 1,000 m circles). They are not needed for the final maps and figures.

## Maps

| File | What it shows |
|---|---|
| `visualizations/maps/bart_catchments_demographics.html` | Block group demographics in each station catchment |
| `visualizations/maps/bart_job_flows.html` | Home-to-work commute flows between block groups |
| `visualizations/maps/station_job_access_by_cutoff.html` | Jobs reachable from each station before and after the cuts, by travel time cutoff |
| `visualizations/maps/station_job_access_scenario1.html` | The same with the Phase 1 station closures added |

Each is one HTML file that works when opened directly or embedded in the site.

## Notes on the results

Millbrae has no post-cut routing result. It is left out of the before-and-after totals instead of being counted as zero jobs lost. Stations with no jobs reachable by walking before the cuts have no percentage change.
