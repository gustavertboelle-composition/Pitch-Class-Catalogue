import os
from dotenv import load_dotenv
from neo4j import GraphDatabase
from neo4j.exceptions import Neo4jError

load_dotenv()
uri = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
auth = (os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"])

pitches = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]

queries = [
    """

    CREATE CONSTRAINT pcs_pitches_list IF NOT EXISTS
    FOR (n:PitchClassSet)
    REQUIRE n.pitches IS :: LIST<INTEGER NOT NULL>

    """,
    """

    CREATE CONSTRAINT pcs_cardinality_int IF NOT EXISTS
    FOR (n:PitchClassSet)
    REQUIRE n.cardinality IS :: INTEGER

    """,
    """

    CREATE CONSTRAINT pcs_pitches_not_null IF NOT EXISTS
    FOR (n:PitchClassSet)
    REQUIRE n.pitches IS NOT NULL

    """,
    """

    CREATE CONSTRAINT pcs_pitches_not_null IF NOT EXISTS
    FOR (n:PitchClassSet)
    REQUIRE n.cardinality IS NOT NULL

    """
]

with GraphDatabase.driver(uri, auth=auth) as driver:
    for query in queries:
        try:
            driver.execute_query(query)
        except Neo4jError as e:
            print(e.code)
            print(e.message)
