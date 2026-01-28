from dotenv import load_dotenv
import chromadb
import os
load_dotenv()

chroma_client = chromadb.CloudClient(
    api_key=os.getenv("CHROMA_DB_API_KEY"),
    tenant=os.getenv("TENANT"),
    database=os.getenv("CHROMA_DB"),
)
