import streamlit as st
import requests

API_URL = st.sidebar.text_input("API URL", value="http://localhost:8000")

st.title("Indic Document Catalog")
st.caption("Search and discover similar documents across Indic-language PDFs")

st.header("Ingest document")
pdf_path = st.text_input("PDF absolute path")
lang = st.text_input("OCR languages (tesseract format)", value="hin+eng")
if st.button("Ingest"):
    payload = {"pdf_path": pdf_path, "lang": lang}
    try:
        r = requests.post(f"{API_URL}/ingest", json=payload, timeout=180)
        st.json(r.json())
    except Exception as e:
        st.error(str(e))

st.divider()
st.header("Search")
query = st.text_input("Query")
top_k = st.slider("Top K", 1, 20, 5)
if st.button("Search"):
    try:
        r = requests.get(f"{API_URL}/search", params={"q": query, "top_k": top_k}, timeout=60)
        data = r.json()
        for item in data.get("results", []):
            st.subheader(f"{item['title']}  (score: {item['score']:.3f})")
            st.write("Tags:", ", ".join(item.get("tags", [])))
            if item.get("summary"):
                st.write(item["summary"])
            st.divider()
    except Exception as e:
        st.error(str(e))
