import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError
from dataclasses import dataclass
from pathlib import Path
import json


load_dotenv()
uri = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
auth = (os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"])

chromatic_agg = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]

@dataclass
class PitchClassSet:
    pitches: list[int]
    name: str | None = None

    @property
    def cardinality(self) -> int:
        return len(self.pitches)

create_empty_set = """

MERGE (n:PitchClassSet {cardinality: 0, pitches: []})

"""

create_subset_of = """

MATCH (n:PitchClassSet {cardinality: $cardinality})
WITH apoc.coll.subtract($chromatic_agg, n.pitches) AS new_pitches, n
UNWIND new_pitches AS new_pitch
MERGE (n2:PitchClassSet {cardinality: $cardinality + 1, pitches: coll.sort(n.pitches + new_pitch)})
MERGE (n) -[:SUBSET_OF]-> (n2) 

"""

create_transposes_to = """

MATCH (n:PitchClassSet), (n2:PitchClassSet)
WHERE n2.pitches = coll.sort([pitch in n.pitches | (pitch + $T) % 12])
MERGE (n) -[:TRANSPOSES_TO {interval: $T}]-> (n2)

"""

create_superset_of = """

MATCH (n:PitchClassSet) -[:SUBSET_OF]-> (n2:PitchClassSet)
MERGE (n2) -[:SUPERSET_OF]-> (n)

"""

create_inverts_to = """

MATCH (n:PitchClassSet), (n2:PitchClassSet)
WHERE n2.pitches = coll.sort([pitch in n.pitches | (12 - pitch) % 12])
MERGE (n) -[:INVERTS_TO]-> (n2)

"""

create_contains_chord = """

    MATCH (m:Mode), (c:Chord)
    WHERE c.cardinality < m.cardinality
    AND all(pitch IN c.pitches WHERE pitch IN m.pitches)
    MERGE (m)-[:CONTAINS_CHORD]->(c)

"""

def create_pcs_labels():

    path = Path(__file__).resolve().parents[3]
    json_path = path / "pitch-class-catalogue.json"

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    chords = []

    for chord in data["chords"]:

        chords.append((chord["name"], chord["pitches"]))

    modes = []

    for mode in data["modes"]:

        modes.append((mode["name"], mode["pitches"]))

    queries = [
        """

        WITH $modes AS modes
        UNWIND modes AS mode
        MATCH (n:PitchClassSet {pitches: mode[1]})
        MATCH (n) -[:TRANSPOSES_TO]->{0, 1} (n2)
        SET n2:Mode, n2.names = coll.distinct(coalesce(n2.names, []) + [mode[0]])

        """,
        """

        WITH $chords AS chords
        UNWIND chords AS chord
        MATCH (n:PitchClassSet {pitches: chord[1]})
        MATCH (n) -[:TRANSPOSES_TO]->{0, 1} (n2)
        SET n2:Chord, n2.names = coll.distinct(coalesce(n2.names, []) + [chord[0]])

        """
    ]

    return queries, modes, chords

def create_transposes_modally_to(pitches, driver):

    get_mode_mask = """

        WITH $pitches as pitches
        MATCH (o:PitchClassSet {pitches: pitches}) -[:TRANSPOSES_TO]->{0, 1} (n:PitchClassSet)
        MATCH (n), (n2:Mode)
        WHERE all(pitch IN n.pitches WHERE pitch in n2.pitches)

        WITH [index IN range(0, size(n2.pitches)-1) | [index, n2.pitches[index]]] AS index_pitch_pairs, 
            n2.pitches as mode_pitches,
            n.pitches as prime_pitches

        RETURN DISTINCT index_pitch_pairs, mode_pitches, prime_pitches

    """
    
    try:
        records, summary, keys = driver.execute_query(get_mode_mask, pitches=pitches)
    except Neo4jError as e:
        print(e.code)
        print(e.message)

    for record in records:

        mapping = {}

        for index_pitch_pair in record["index_pitch_pairs"]:

            mapping[index_pitch_pair[0]] = index_pitch_pair[1]

        inverse = {value: key for key, value in mapping.items()}

        prime_pitches = record["prime_pitches"]
        prime_pitch_indices = [inverse[pitch] for pitch in prime_pitches]

        transformed_pitch_indices = {}

        for key in range(1, len(mapping)):

            transformed_pitch_indices[key] = [(i + key) % len(mapping) for i in prime_pitch_indices]

        transformed_pitches = []

        for T_index, pitch_indices in transformed_pitch_indices.items():

            transformed_pitches.append([T_index, sorted([mapping[pitch_index] for pitch_index in pitch_indices])])

        create_transposition_interval = """

            MATCH (n:PitchClassSet {pitches: $prime_pitches})
            UNWIND $transformed_pitches AS transformed_pitch_set
            MATCH (n2:PitchClassSet {pitches: transformed_pitch_set[1]})
            MERGE (n) -[:TRANSPOSES_MODALLY_TO {mode: $mode_pitches, steps: transformed_pitch_set[0]}]-> (n2)

        """

        try:
            records, summary, keys = driver.execute_query(create_transposition_interval, 
                                                        prime_pitches=prime_pitches,
                                                        transformed_pitches=transformed_pitches,
                                                        mode_pitches=record["mode_pitches"])
        except Neo4jError as e:
            print(e.code)
            print(e.message)

with GraphDatabase.driver(uri, auth=auth) as driver:
    try:
        records, summary, keys = driver.execute_query(create_empty_set, chromatic_agg=chromatic_agg)
    except Neo4jError as e:
        print(e.code)
        print(e.message)

    for i in range(len(chromatic_agg)):    
        try:
            records, summary, keys = driver.execute_query(create_subset_of, chromatic_agg=chromatic_agg, cardinality=i)
        except Neo4jError as e:
            print(e.code)
            print(e.message)

    for i in range(1, len(chromatic_agg)):    
            try:
                records, summary, keys = driver.execute_query(create_transposes_to, T=i)
            except Neo4jError as e:
                print(e.code)
                print(e.message)

    try:
        records, summary, keys = driver.execute_query(create_superset_of)
    except Neo4jError as e:
        print(e.code)
        print(e.message)

    try:
        records, summary, keys = driver.execute_query(create_inverts_to)
    except Neo4jError as e:
        print(e.code)
        print(e.message)

    try:
        records, summary, keys = driver.execute_query(create_contains_chord)
    except Neo4jError as e:
        print(e.code)
        print(e.message)

    queries, modes, chords = create_pcs_labels()

    try:
        records, summary, keys = driver.execute_query(queries[0], modes=modes)
    except Neo4jError as e:
        print(e.code)
        print(e.message)

    try:
        records, summary, keys = driver.execute_query(queries[1], chords=chords)
    except Neo4jError as e:
        print(e.code)
        print(e.message)

    path = Path(__file__).resolve().parents[3]
    json_path = path / "pitch-class-catalogue.json"

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for chord in data["chords"]:

        create_transposes_modally_to(chord["pitches"], driver)
