# RAG Knowledge Assistant

## Project Overview

RAG Knowledge Assistant is a backend application built using FastAPI, ChromaDB, Ollama, and LangGraph. The system allows users to upload PDF documents, store document embeddings in a vector database, and ask questions based on the uploaded documents.

The application uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from documents before generating answers with an LLM.

---

## Features

* PDF Upload
* PDF Parsing
* Text Chunking
* Embedding Generation
* ChromaDB Vector Storage
* Semantic Search
* Multi-PDF Support
* Session-Based Chat History
* LangGraph Workflow
* Document CRUD Operations
* Environment Variable Configuration
* Logging
* Error Handling
* Pydantic Validation

---

## Technology Stack

* Python
* FastAPI
* ChromaDB
* Sentence Transformers
* Ollama
* Llama3
* SQLite
* LangGraph
* Pydantic

---

## Project Architecture

PDF Upload

↓

PDF Loader

↓

Chunking

↓

Embeddings

↓

ChromaDB Storage

↓

User Question

↓

Retriever Search

↓

Relevant Chunks

↓

LLM (Llama3)

↓

Generated Answer

↓

Save Conversation History

---

## Folder Structure

app/

* api/
* chunking/
* database/
* embeddings/
* graph/
* loaders/
* memory/
* models/
* prompts/
* retriever/
* services/
* utils/
* vectorstore/

storage/

* documents/
* chromadb/
* sqlite/

---

## Available APIs

### Document APIs

* POST /documents/upload
* GET /documents/list
* GET /documents/read
* GET /documents/chunks
* GET /documents/embeddings
* GET /documents/store
* GET /documents/search
* PUT /documents/rename
* DELETE /documents/{filename}

### Chat APIs

* POST /chat
* POST /chat/graph
* GET /history/{session_id}
* GET /sessions
* DELETE /history/{session_id}
* DELETE /history

---

## Environment Variables

APP_NAME=RAG Knowledge Assistant

CHROMA_PATH=storage/chromadb

DOCUMENT_STORAGE=storage/documents

SQLITE_DB_PATH=storage/sqlite/chat_history.db

COLLECTION_NAME=rag_knowledge_base

OLLAMA_MODEL=llama3

---

## How to Run

1. Create virtual environment

python -m venv venv

2. Activate virtual environment

venv\Scripts\activate

3. Install dependencies

pip install -r requirements.txt

4. Start Ollama

ollama run llama3

5. Run FastAPI server

uvicorn main:app --reload

6. Open Swagger UI

http://127.0.0.1:8000/docs

---

## Future Improvements

* Frontend UI
* Docker Support
* Authentication
* Hybrid Search
* Re-ranking
* Cloud Deployment

---

## Author

Aniket Bhoi
