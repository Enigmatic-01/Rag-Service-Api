from rag.vector_store_rag import get_vectorstore_for_user
def get_retriever(data):
    
    vectorstore = get_vectorstore_for_user(data["user_id"])
    
    return vectorstore.as_retriever(search_kwargs={"k": 2}).invoke(data["question"])
