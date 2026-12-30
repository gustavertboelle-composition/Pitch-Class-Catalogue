import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError
from dataclasses import dataclass
import argparse
from pathlib import Path
from tabulate import tabulate

load_dotenv()
uri = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
auth = (os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"])

def get_intersection_over_T(pitches: list[int]):

    query = """

        WITH $pitches as pitches
        MATCH (n:PitchClassSet {pitches: pitches})
        MATCH (n) -[r:TRANSPOSES_TO]-> (n2:PitchClassSet)
        WITH n, r, n2, apoc.coll.intersection(n.pitches, n2.pitches) AS common_pitches
        RETURN 
            r.interval AS interval, 
            size(common_pitches) AS number_of_common_pitches, 
            common_pitches, 
            apoc.coll.subtract(n.pitches, common_pitches) AS old_pitches, 
            apoc.coll.subtract(n2.pitches, common_pitches) AS new_pitches,
            n2.pitches AS definition
        ORDER BY number_of_common_pitches DESC

    """

    with GraphDatabase.driver(uri, auth=auth) as driver:
        try:
            result, summary, keys = driver.execute_query(query, pitches=pitches)
        except Neo4jError as e:
            print(e.code)
            print(e.message)

    return result, summary, keys

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("pitch_class_set", type=int, nargs="+")

    args = parser.parse_args()

    result, summary, keys = get_intersection_over_T(args.pitch_class_set)

    print(tabulate(result, headers="keys", tablefmt="rounded_grid"))
