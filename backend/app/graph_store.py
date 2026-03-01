from neo4j import GraphDatabase
from .config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD


class GraphStore:
    def __init__(self):
        self.driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    def close(self):
        self.driver.close()

    def upsert_document(self, doc: dict):
        query = """
        MERGE (d:Document {doc_id: $doc_id})
        SET d.title = $title,
            d.path = $path,
            d.language = $language,
            d.summary = $summary,
            d.embedding = $embedding
        WITH d
        UNWIND $tags AS tag
        MERGE (t:Tag {name: tag})
        MERGE (d)-[:HAS_TAG]->(t)
        """
        with self.driver.session() as session:
            session.run(query, **doc)

    def get_all_documents(self):
        query = """
        MATCH (d:Document)
        OPTIONAL MATCH (d)-[:HAS_TAG]->(t:Tag)
        RETURN d.doc_id AS doc_id,
               d.title AS title,
               d.summary AS summary,
               d.embedding AS embedding,
               collect(t.name) AS tags
        """
        with self.driver.session() as session:
            rows = session.run(query)
            return [r.data() for r in rows]
