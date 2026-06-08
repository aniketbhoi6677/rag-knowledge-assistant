import os
from dotenv import load_dotenv

load_dotenv()


APP_NAME = "RAG Knowledge Assistant"

CHROMA_PATH = "storage/chromadb"

DOCUMENT_STORAGE = "storage/documents"

SQLITE_DB_PATH = "storage/sqlite/chat_history.db"

COLLECTION_NAME = "rag_knowledge_base"

OLLAMA_MODEL = "llama3"

API_KEY = "aniket123"

