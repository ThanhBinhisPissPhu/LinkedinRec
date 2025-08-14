from langchain_community.embeddings.sentence_transformer import SentenceTransformerEmbeddings
from dotenv import load_dotenv
import os

from app.utils.config import load_config

load_dotenv(override=True)
config = load_config()
model_name = config.get("model", "embedding_model")

def load_embedding_model(model_name: str):
    embeddings = SentenceTransformerEmbeddings(
        model_name=model_name,
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )
    
    print(f'Successfully loaded {model_name} embedding model')
    return embeddings

# Initialize models only once using a function to prevent multiple initializations
def initialize_retrieval_models():
    global embedding_model
    embedding_model = load_embedding_model(model_name)

# Initialize the models when the module is imported
initialize_retrieval_models()

