.PHONY: neo4j api ui

neo4j:
	docker compose up -d neo4j

api:
	uvicorn backend.app.main:app --reload --port 8000

ui:
	streamlit run frontend/app.py --server.port 8501
