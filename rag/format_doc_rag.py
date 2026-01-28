def yt_format_docs(docs):
     return "\n\n".join(
        f"[Page {d.metadata.get('video_id')}]\n{d.page_content}"
        for d in docs)



def pdf_format_docs(docs):
    return "\n\n".join(
        f"[Page {d.metadata.get('page')}]\n{d.page_content}"
        for d in docs
)
