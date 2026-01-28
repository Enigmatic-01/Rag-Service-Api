from langchain_core.runnables import (RunnableParallel,RunnableLambda,RunnablePassthrough,)
from rag.retrievers_rag import get_retriever
from rag.prompt_templates_rag import prompt
from rag.models_rag import llm_model
from langchain_community.document_loaders.youtube import YoutubeLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from rag.format_doc_rag import yt_format_docs,pdf_format_docs
from rag.embed_rag import yt_embed,pdf_embed
from rag.yt_fun_rag import yt_docs_converter,extract_video_id





pdf_embed_chain = RunnableLambda(lambda x: pdf_embed(x))

pdf_chain = (RunnableParallel(
    {
        "context": RunnableLambda(lambda x: get_retriever(x)) | RunnableLambda(pdf_format_docs),
        "question": RunnableLambda(lambda x: str(x["question"]))
    }
    )|prompt |llm_model)



yt_embed_chain = (
    RunnableParallel(
        {
            "chunks": (
                RunnableLambda(
                    lambda x: YoutubeLoader.from_youtube_url(
                        youtube_url=x["url"],
                        add_video_info=False
                    ).load()[0].page_content
                )
                | RunnableLambda(
                    lambda text: RecursiveCharacterTextSplitter(
                        chunk_size=300,
                        chunk_overlap=0
                    ).split_text(text)
                )
            ),
            "video_id": RunnableLambda(lambda x: extract_video_id(x["url"])),
            "user_id": RunnableLambda(lambda x: x["user_id"]),
        }
    )
    | RunnableLambda(yt_docs_converter)
    | RunnableLambda(yt_embed)
)


yt_chain = (
    RunnableParallel(
        {
            "context": (
                RunnableLambda(lambda x: get_retriever(x))| RunnableLambda(yt_format_docs)
            ),
            "question": RunnableLambda(lambda x: str(x["question"]))
        }
    )
    | prompt
    | llm_model
)