from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from dotenv import load_dotenv
load_dotenv()
embedding_model = OpenAIEmbeddings(model="text-embedding-3-large")

llm_model = ChatOpenAI()