from langchain_chroma import Chroma
from rag.models_rag import embedding_model as embeddings
from dotenv import load_dotenv
from rag.main_rag import TODAY, YESTERDAY
from configs.chroma_db_config import chroma_client

load_dotenv()


def get_vectorstore_for_user(user_id: str):
    """
    Create or load a Chroma vectorstore for a specific user.
    This runs ONLY when user_id is available.
    """
    uid = user_id or "demo_user"

    collection_name = f"user_{uid}_{TODAY}"

    vectorstore = Chroma(
        client=chroma_client,
        collection_name=collection_name,
        embedding_function=embeddings,
    )

    # Optional cleanup of yesterday's collection
    try:
        chroma_client.delete_collection(f"user_{uid}_{YESTERDAY}")
    except Exception:
        pass

    return vectorstore
