from langchain_core.prompts import PromptTemplate

prompt = PromptTemplate(
    template="""
You are a helpful assistant.
Answer ONLY using the context below.
If the answer is not present, say "I don't know."

Context:
{context}

Question:
{question}
""",
    input_variables=["context", "question"],
)

