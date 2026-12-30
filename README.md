# Pitch-Class-Catalogue

## Overview

Explore modes, chords and their transpositions in a Neo4j graph. The analysis scripts compare a pitch-class set with its transpositions and search for common chords between modes.

## Catalogue and scripts

- `pitch-class-catalogue.json` contains named modes and chords used to build the graph.
- `pitch-class-relation-catalogue.json` contains work-in-progress progression data.
- `src/graph/scripts/` defines database constraints and builds the graph.
- `src/analysis/scripts/` contains the command-line analysis tools.

## Setup

Use Python 3.10+ and a dedicated local Neo4j database at `neo4j://127.0.0.1:7687`. The initialization script uses property type and existence constraints that require Neo4j Enterprise Edition.

From the repository root in PowerShell, run

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set your Neo4j username and password in the local `.env` file. Start Neo4j, then run these scripts once against the empty database.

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
