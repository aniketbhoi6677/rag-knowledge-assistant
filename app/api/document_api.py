# This file handles all document-related API endpoints.
# It includes PDF upload, PDF reading, chunk creation, embedding generation,
# vector storage, document search, document listing, renaming, and deletion.

# Import APIRouter to create API routes separately from main.py.
# Import UploadFile to handle uploaded files.
# Import File to receive files from form-data.
# Import Body to receive JSON body data from the request.
from fastapi import APIRouter, UploadFile, File, Body


# Import load_pdf function.
# This function reads a PDF file and extracts text from it.
from app.loaders.pdf_loader import load_pdf


# Import create_chunks function.
# This function splits large PDF text into smaller text chunks.
from app.chunking.text_chunker import create_chunks


# Import get_embeddings function.
# This function converts text chunks into numerical vectors.
from app.embeddings.embedding_model import get_embeddings


# Import os module.
# This is used for file path creation, checking file existence,
# listing files, deleting files, and renaming files.
import os


# Import uuid module.
# This is used to generate a unique document ID for each uploaded file.
import uuid


# Import ChromaDB store and delete functions.
# store_chunks saves chunks and embeddings into ChromaDB.
# delete_document_vectors deletes vectors related to a deleted document.
from app.vectorstore.chroma_store import store_chunks, delete_document_vectors


# Import search_documents function.
# This function searches relevant chunks from ChromaDB based on the user query.
from app.retriever.retriever import search_documents


# Create an APIRouter instance.
# All document-related endpoints will be registered inside this router.
# Later, this router will be added to the main FastAPI app in main.py.
router = APIRouter()


# This is a health check endpoint for the document API.
# When the user hits GET /documents, this function will run.
@router.get("/documents")
def get_documents():

    # Return a simple JSON response.
    # This confirms that the document API is working.
    return {
        "message": "Document API Working"
    }


# This endpoint is used to upload a PDF document.
# When the user sends a POST request to /documents/upload,
# FastAPI will receive the uploaded file.
@router.post("/documents/upload")
async def upload_document(

    # file is required.
    # UploadFile represents the uploaded file.
    # File(...) means this field is mandatory.
    file: UploadFile = File(...)
):

    # Generate a unique document ID.
    # uuid.uuid4() creates a random unique ID.
    # str() converts that ID into string format.
    document_id = str(uuid.uuid4())

    # Create the full file path where the uploaded file will be saved.
    # Example:
    # storage/documents/myfile.pdf
    file_path = os.path.join(
        "storage",
        "documents",
        file.filename
    )

    # Open the file path in write-binary mode.
    # "wb" means write binary.
    # PDF files are binary files, so we use "wb".
    with open(file_path, "wb") as buffer:

        # Read the uploaded file content asynchronously.
        # await is used because file.read() is an async operation.
        content = await file.read()

        # Write the uploaded file content into the local storage folder.
        buffer.write(content)

    # Return success response after uploading the file.
    # The response contains status, document_id, and filename.
    return {
        "status": "success",
        "document_id": document_id,
        "filename": file.filename
    }


# This endpoint is used to read a PDF document.
# The user provides filename as a query parameter.
# Example:
# GET /documents/read?filename=test.pdf
@router.get("/documents/read")
def read_document(filename: str):

    # Create the full path of the requested PDF file.
    # Example:
    # storage/documents/test.pdf
    file_path = os.path.join(
        "storage",
        "documents",
        filename
    )

    # Check whether the file exists or not.
    # If the file does not exist, return an error response.
    if not os.path.exists(file_path):
        return {
            "status": "error",
            "message": "Document not found"
        }

    # Read the PDF and extract text from it.
    # load_pdf() returns the extracted text.
    text = load_pdf(file_path)

    # Return the filename and first 1000 characters of extracted text.
    # This is useful for testing whether PDF reading is working properly.
    return {
        "filename": filename,
        "text": text[:1000]
    }


# This endpoint is used to split PDF text into chunks.
# Chunks are small pieces of text created from a large document.
# Example:
# GET /documents/chunks?filename=test.pdf
@router.get("/documents/chunks")
def get_chunks(filename: str):

    # Create the full path of the PDF file.
    file_path = os.path.join(
        "storage",
        "documents",
        filename
    )

    # Check whether the file exists.
    # If not found, return an error response.
    if not os.path.exists(file_path):
        return {
            "status": "error",
            "message": "Document not found"
        }

    # Extract text from the PDF file.
    text = load_pdf(file_path)

    # Split the extracted text into smaller chunks.
    chunks = create_chunks(text)

    # Return chunk information.
    # total_chunks shows how many chunks were created.
    # first_chunk shows the first chunk for testing.
    return {
        "filename": filename,
        "total_chunks": len(chunks),
        "first_chunk": chunks[0]
    }


# This endpoint is used to generate vector embeddings from PDF chunks.
# Embeddings are numerical representations of text.
# They are used for semantic search in the RAG pipeline.
@router.get("/documents/embeddings")
def generate_embeddings(filename: str):

    # Create the full path of the PDF file.
    file_path = os.path.join(
        "storage",
        "documents",
        filename
    )

    # Check whether the document exists.
    # If not found, return error response.
    if not os.path.exists(file_path):
        return {
            "status": "error",
            "message": "Document not found"
        }

    # Read and extract text from PDF.
    text = load_pdf(file_path)

    # Convert the full text into smaller chunks.
    chunks = create_chunks(text)

    # Generate embeddings for all chunks.
    # Each chunk will be converted into a vector.
    embeddings = get_embeddings(chunks)

    # Return embedding details.
    # len(chunks) gives total chunks.
    # len(embeddings[0]) gives vector dimension.
    # Example: 384-dimensional vector.
    return {
        "filename": filename,
        "total_chunks": len(chunks),
        "embedding_dimension": len(embeddings[0])
    }


# This endpoint is used to store document vectors in ChromaDB.
# It reads PDF, creates chunks, generates embeddings,
# and stores chunks + embeddings in the vector database.
@router.get("/documents/store")
def store_document_vectors(filename: str):

    # Create the full path of the PDF file.
    file_path = os.path.join(
        "storage",
        "documents",
        filename
    )

    # Check whether the document exists.
    # If not found, return error response.
    if not os.path.exists(file_path):
        return {
            "status": "error",
            "message": "Document not found"
        }

    # Extract text from the PDF.
    text = load_pdf(file_path)

    # Split the extracted text into chunks.
    chunks = create_chunks(text)

    # Generate vector embeddings for the chunks.
    embeddings = get_embeddings(chunks)

    # Store chunks and embeddings into ChromaDB.
    # filename is also passed as metadata source.
    result = store_chunks(
        chunks=chunks,
        embeddings=embeddings,
        filename=filename
    )

    # Return the result received from ChromaDB storage function.
    return result


# This endpoint is used to search inside stored documents.
# User provides a query and optionally a filename.
# Example:
# GET /documents/search?query=leave policy&filename=policy.pdf
@router.get("/documents/search")
def search_document(query: str, filename: str = None):

    # Search relevant document chunks based on the user query.
    # If filename is provided, search will be limited to that file.
    # If filename is None, search can happen across all stored documents.
    results = search_documents(
        query=query,
        filename=filename
    )

    # Return search query, filename, and search results.
    # Results usually contain documents, metadata, and scores.
    return {
        "query": query,
        "filename": filename,
        "results": results
    }


# This endpoint lists all uploaded documents.
# It reads all files inside the storage/documents folder.
@router.get("/documents/list")
def list_documents():

    # Define the folder where uploaded documents are stored.
    documents_folder = "storage/documents"

    # Get all files from the documents folder.
    files = os.listdir(documents_folder)

    # Create an empty list to store document details.
    documents = []

    # Loop through each file in the folder.
    for file in files:

        # Add filename and file path to the documents list.
        documents.append({
            "filename": file,
            "path": f"{documents_folder}/{file}"
        })

    # Return total document count and document details.
    return {
        "total_documents": len(documents),
        "documents": documents
    }


# This endpoint deletes a document.
# The filename is passed directly in the URL path.
# Example:
# DELETE /documents/test.pdf
@router.delete("/documents/{filename}")
def delete_document(filename: str):

    # Create the full path of the file to be deleted.
    file_path = os.path.join(
        "storage",
        "documents",
        filename
    )

    # Check whether the file exists.
    # If the file is not found, return error response.
    if not os.path.exists(file_path):
        return {
            "status": "error",
            "message": "Document not found"
        }

    # Delete the PDF file from local storage.
    os.remove(file_path)

    # Delete related vectors from ChromaDB.
    # This is important because if the file is deleted,
    # its embeddings should also be removed.
    vector_result = delete_document_vectors(filename)

    # Return success response after deleting the document and vectors.
    return {
        "status": "success",
        "message": f"{filename} deleted successfully",
        "vector_delete_result": vector_result
    }


# This endpoint renames an uploaded document.
# It receives old_filename and new_filename from JSON body.
# Example request body:
# {
#   "old_filename": "old.pdf",
#   "new_filename": "new.pdf"
# }
@router.put("/documents/rename")
def rename_document(data: dict = Body(...)):

    # Get old filename from request body.
    old_filename = data["old_filename"]

    # Get new filename from request body.
    new_filename = data["new_filename"]

    # Create the full path for the old file.
    old_path = os.path.join(
        "storage",
        "documents",
        old_filename
    )

    # Create the full path for the new renamed file.
    new_path = os.path.join(
        "storage",
        "documents",
        new_filename
    )

    # Check whether the old file exists.
    # If old file does not exist, return error response.
    if not os.path.exists(old_path):
        return {
            "status": "error",
            "message": "Document not found"
        }

    # Rename the file from old name to new name.
    os.rename(old_path, new_path)

    # Return success response after renaming the document.
    return {
        "status": "success",
        "message": f"{old_filename} renamed to {new_filename}"
    }