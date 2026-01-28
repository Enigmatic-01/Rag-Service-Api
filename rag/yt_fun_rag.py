from dotenv import load_dotenv
from langchain_core.documents import Document
import hashlib


def extract_video_id(url: str):
    return url.split("v=")[-1].split("&")[0] if "v=" in url else url.split("/")[-1]

load_dotenv()
def yt_docs_converter(data):
    chunks = data["chunks"]
    video_id = data["video_id"]
    documents = []

    for idx, content in enumerate(chunks):
        raw = f"{video_id}:{idx}:{content}"
        chunk_id = hashlib.sha256(raw.encode("utf-8")).hexdigest()

        documents.append(
            Document(
                page_content=content,
                metadata={
                    "chunk_id": chunk_id,
                    "chunk_index": idx,
                    "source": "youtube",
                    "video_id": video_id,
                }
            )
        )
    
    return {
        "documents": documents,
        "video_id": video_id,
        "user_id": data["user_id"],
    }








