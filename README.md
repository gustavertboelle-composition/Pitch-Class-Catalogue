# Pitch-Class-Catalogue

## Overview

Explore modes, chords and their transpositions in a Neo4j graph. The analysis scripts compare a pitch-class set with its transpositions and search for common chords between modes.

## Catalogue and scripts

- `pitch-class-catalogue.json` contains named modes and chords used to build the graph.
- `pitch-class-relation-catalogue.json` contains work-in-progress progression data.
- `src/graph/scripts/` defines database constraints and builds the graph.
- `src/analysis/scripts/` contains the command-line analysis tools.

## Setup

Using an existing Windows database from Android? Follow the [tablet connection guide](TABLET.md) and skip local initialization.

Use Python 3.10+ and a dedicated local Neo4j database at `neo4j://127.0.0.1:7687`. The initialization script uses property type and existence constraints that require Neo4j Enterprise Edition.

From the repository root in PowerShell, run

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `NEO4J_USERNAME` (formerly `NEO4J_USER`) and `NEO4J_PASSWORD` in the ignored `.env` file. `NEO4J_URI` defaults to `neo4j://127.0.0.1:7687`. Shell variables take precedence.

For an existing database, skip initialization and go directly to Analysis. For a new empty database, start Neo4j and run these scripts once.

```powershell
python src/graph/scripts/initialize-database.py
python src/graph/scripts/create-graph.py
```

## Analysis

Compare a major triad with its transpositions and inspect the modulation search options.

```powershell
python src/analysis/scripts/intersection_over_T.py 0 4 7
python src/analysis/scripts/common_chord_modulations.py --help
```
