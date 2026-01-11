from langchain_community.embeddings.openai import OpenAIEmbeddings
from langchain_community.llms.openai import OpenAI

from dotenv import load_dotenv
import os

load_dotenv()  # Load environment variables from .env file
key = os.getenv("APIKEY")


def get_embedding_function() -> OpenAIEmbeddings:
    embeddings = OpenAIEmbeddings(model="text-embedding-3-large", api_key=key)
    return embeddings


def get_gpt_model() -> OpenAI:
    model = OpenAI(model="gpt-4o-mini", api_key=key)
    return model
