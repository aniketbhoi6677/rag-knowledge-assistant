# Import the ChromaDB library.
# ChromaDB is a vector database used to store and retrieve embeddings.
# It allows semantic search by comparing vector similarity.
import chromadb


# Import load_dotenv from python-dotenv.
# This function loads environment variables from the .env file.
from dotenv import load_dotenv


# Import the os module.
# It is used to access operating system functionality,
# such as reading environment variables.
import os


# Load all environment variables from the .env file.
# After this, values such as CHROMA_PATH and COLLECTION_NAME
# can be accessed using os.getenv().
load_dotenv()


# Create a persistent ChromaDB client.
# PersistentClient stores data permanently on disk.
# The database location is read from the CHROMA_PATH environment variable.
# Example:
# CHROMA_PATH=storage/chromadb
client = chromadb.PersistentClient(
    path=os.getenv("CHROMA_PATH")
)


# Create a collection or get an existing collection.
# A collection is similar to a table in a database.
# It stores documents, embeddings, IDs, and metadata.
# If the collection already exists, it is reused.
# If it does not exist, it is created automatically.
collection = client.get_or_create_collection(
    name=os.getenv("COLLECTION_NAME")
)


# Define a function to store chunks and embeddings in ChromaDB.
#
# Parameters:
# chunks -> list of text chunks
# embeddings -> list of vector embeddings
# filename -> source PDF/document name
def store_chunks(chunks, embeddings, filename: str):

    # Create an empty list for chunk IDs.
    # Each chunk must have a unique identifier.
    ids = []

    # Create an empty list for metadata.
    # Metadata stores additional information about each chunk.
    metadatas = []

    # Loop through all chunks.
    # range(len(chunks)) gives indexes from 0 to total_chunks - 1.
    for index in range(len(chunks)):

        # Create a unique ID for each chunk.
        #
        # Example:
        # LEAVE POLICY 2025.pdf_chunk_0
        # LEAVE POLICY 2025.pdf_chunk_1
        ids.append(f"{filename}_chunk_{index}")

        # Create metadata for each chunk.
        #
        # source:
        #   Original PDF/document name
        #
        # chunk_index:
        #   Position of the chunk inside the document
        metadatas.append({
            "source": filename,
            "chunk_index": index
        })

    # Fetch all existing IDs from the collection.
    #
    # This is used to prevent duplicate storage.
    existing_ids = collection.get()["ids"]

    # Create empty lists for new records only.
    #
    # If a chunk already exists, it will not be stored again.
    new_chunks = []
    new_embeddings = []
    new_ids = []
    new_metadatas = []

    # Loop through generated IDs.
    #
    # enumerate() returns:
    # i = index
    # chunk_id = current chunk ID
    for i, chunk_id in enumerate(ids):

        # Check whether the chunk already exists.
        if chunk_id not in existing_ids:

            # Add the chunk text.
            new_chunks.append(chunks[i])

            # Add the embedding vector.
            new_embeddings.append(embeddings[i])

            # Add the unique chunk ID.
            new_ids.append(chunk_id)

            # Add metadata.
            new_metadatas.append(metadatas[i])

    # Check if there are any new chunks to store.
    #
    # If all chunks already exist,
    # return a warning instead of storing duplicates.
    if len(new_chunks) == 0:

        return {
            "status": "warning",
            "message": "Document vectors already exist",
            "filename": filename
        }

    # Store new data inside ChromaDB.
    collection.add(

        # Actual chunk text.
        documents=new_chunks,

        # Embedding vectors.
        #
        # SentenceTransformer returns NumPy arrays.
        # ChromaDB expects Python lists.
        # Therefore, each embedding is converted using tolist().
        embeddings=[
            embedding.tolist()
            for embedding in new_embeddings
        ],

        # Unique chunk IDs.
        ids=new_ids,

        # Metadata information.
        metadatas=new_metadatas
    )

    # Return success response.
    #
    # stored_chunks shows how many chunks were stored.
    return {
        "status": "success",
        "filename": filename,
        "stored_chunks": len(new_chunks)
    }


# Define a function to delete vectors for a specific document.
#
# Parameter:
# filename -> document name whose vectors should be removed
def delete_document_vectors(filename: str):

    # Retrieve records whose metadata source matches the filename.
    #
    # Example:
    # source = "LEAVE POLICY 2025.pdf"
    results = collection.get(
        where={
            "source": filename
        }
    )

    # Extract IDs of matching vectors.
    ids = results["ids"]

    # Check whether any vectors were found.
    if len(ids) == 0:

        # Return warning if no matching vectors exist.
        return {
            "status": "warning",
            "message": "No vectors found for this document"
        }

    # Delete all matching vectors using their IDs.
    collection.delete(ids=ids)

    # Return success response.
    #
    # deleted_vectors shows how many vectors were removed.
    return {
        "status": "success",
        "deleted_vectors": len(ids)
    }









#Correct:
#- A persistent ChromaDB client has been used.
#- The get_or_create_collection method has been implemented correctly.
#- Existing IDs are checked to prevent duplicate vector storage.
#- Metadata correctly stores the source filename and chunk index.
#- The delete function removes vectors based on the document filename/source.

