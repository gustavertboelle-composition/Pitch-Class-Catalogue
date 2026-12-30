import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError
from dataclasses import dataclass
from pathlib import Path
import argparse
from tabulate import tabulate

load_dotenv()
uri = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
auth = (os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"])

def find_common_chord_modulations(mode: str, steps: int, root: int, chords: list[str], new_modes: list[str]):

    query = f"""

        WITH $mode as mode
        MATCH (n:Mode)
        WHERE mode IN n.names
        WITH n
        ORDER BY n.pitches
        LIMIT 1
        MATCH p = (n1:Mode WHERE n1.pitches = coll.sort([pitch IN n.pitches | (pitch + $root) % 12]))
            (
                (a) -[r:CONTAINS_CHORD]-> (b:Chord) <-[r2:CONTAINS_CHORD]- (c:Mode)
                    WHERE a <> c 
                    AND (
                        size($chords) = 0 
                        OR ANY(name IN b.names WHERE name IN $chords)
                    )
                    AND (
                        size($new_modes) = 0 
                        OR ANY(name IN c.names WHERE name IN $new_modes)
                    )
            ){{{steps}}}
        RETURN [node IN nodes(p) | node {{ .names, .pitches }}] AS chain
        
    """

    with GraphDatabase.driver(uri, auth=auth) as driver:
        try:
            result, summary, keys = driver.execute_query(query, mode=mode, root=root, chords=chords, new_modes=new_modes)
        except Neo4jError as e:
            print(e.code)
            print(e.message)
            raise

    return result, summary, keys

if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("mode", type=str)
    parser.add_argument("--steps", type=int, default=1)
    parser.add_argument("--root", type=int, default=0)
    parser.add_argument("--chords", type=str, nargs="+", default=[])
    parser.add_argument("--new_modes", type=str, nargs="+", default=[])

    args = parser.parse_args()

    result, summary, keys = find_common_chord_modulations(mode=args.mode, steps=args.steps, root=args.root, 
                                                          chords=args.chords, new_modes=args.new_modes)

    rows = []

    for record in result:
        row = []
        for node in record["chain"]:
            row.append(node["names"])
            row.append(node["pitches"])
        rows.append(row)

    headers = ["Start Mode", "Start Definition"] + [
        header
        for i in range(1, args.steps + 1)
        for header in (
            f"Chord {i}",
            f"Chord {i} Definition",
            f"Mode {i}",
            f"Mode {i} Definition"
        )
    ]

    print(tabulate(rows, headers=headers, tablefmt="simple"))
