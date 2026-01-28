import hashlib
from rag.vector_store_rag import get_vectorstore_for_user
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from rag.main_rag import TODAY
import requests, tempfile
import os
from urllib.parse import urlparse
from configs.supabase_db_config import supabase


def pdf_embed(data: str):
    vectorstore=  get_vectorstore_for_user(data["user_id"])
    file_url = data["file_url"]
    
    file_name = os.path.basename(urlparse(file_url).path)
    yield {"status": f"Preparing to download '{file_name}' from Supabase..."}
    signed = supabase.storage.from_("docs").create_signed_url(
        file_name, 300
    )
    yield {"status": f"Signed url '{signed["signedURL"]}' from Supabase..."}
    r = requests.get(signed["signedURL"], timeout=30)
    r.raise_for_status()

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    tmp.write(r.content)
    tmp.close()
    
    yield {"status": tmp.name}
    yield {"status": "Loading pages"}
    try:
        # 1. Load PDF pages
        loader = PyPDFLoader(tmp.name)
        documents = loader.load()
        if not documents:
            yield {"error": "No PDF pages found"}

            return {"error": "No PDF pages found"}

        new_docs = []
        new_ids = []
        yield {"status": "Embedding pages"}
        
        for doc in documents:
            page_num = doc.metadata.get("page", 0)

            raw = f"{file_name}:page:{page_num}:{doc.page_content}"
            chunk_id = hashlib.sha256(raw.encode("utf-8")).hexdigest()

            doc.metadata.update({
                "chunk_id": chunk_id,
                "page": page_num,
                "source": "pdf",
                "file_name": file_name,
                "date": TODAY,
            })

            new_docs.append(doc)
            new_ids.append(chunk_id)

        # 2. Deduplicate safely
      
            existing = vectorstore._collection.get(ids=new_ids)
            existing_ids = set(existing["ids"])
        

        final_docs = []
        final_ids = []

        for doc in new_docs:
            cid = doc.metadata["chunk_id"]
            if cid not in existing_ids:
                final_docs.append(doc)
                final_ids.append(cid)

        if not final_docs:
            return {"success": "PDF already embedded"}

        vectorstore.add_documents(final_docs, ids=final_ids)
    
        return {"success": f"Embedded {len(final_docs)} pages"}
    
    finally:
        yield {"status": "Done"}
        # 3. ALWAYS cleanup
        if os.path.exists(tmp.name):
            os.remove(tmp.name)


def yt_embed(data):
    documents = data["documents"]
    video_id = data["video_id"]
    vectorstore=  get_vectorstore_for_user(data["user_id"])

    if not isinstance(documents, list):
        return{"error":"documents is not a list"}
    
 
    if not all(isinstance(doc, Document) for doc in documents):
        return{"error":" Not all items are Document objects"}
    try:
        ids = [doc.metadata["chunk_id"] for doc in documents]
    except Exception as e:
        return{"error":e}
        

    existing = vectorstore._collection.get(ids=ids)
    existing_ids = set(existing["ids"])

    new_docs = []
    new_ids = []

    for doc in documents:
        cid = doc.metadata["chunk_id"]
        if cid not in existing_ids:
            doc.metadata.update({
                "date": TODAY,
                "file_path": f"youtube:{video_id}",
            })
            new_docs.append(doc)
            new_ids.append(cid)

    if not new_docs:
        return {"success":"YouTube video already fully embedded"}
        

    vectorstore.add_documents(new_docs, ids=new_ids)
    return{"success":f"Embedded {len(new_docs)} new chunks"}

