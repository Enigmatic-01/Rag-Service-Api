from rag.piplines_rag import pdf_chain, yt_chain

def pdf_chain_invoke(data):
    for chunk in pdf_chain.stream(data):
        if hasattr(chunk, "content"):
            yield str(chunk.content)  # <- ensure string

def yt_chain_invoke(data):
    print(data)
    for chunk in yt_chain.stream(data):
        if hasattr(chunk, "content"):
            yield str(chunk.content)