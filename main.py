# Import the FastAPI class.
# FastAPI is a modern Python web framework used to build APIs.
from fastapi import FastAPI


# Import the router object from document_api.py.
# "router as document_router" means we are renaming the imported router
# to document_router for better readability.
# This router contains document-related endpoints such as upload,
# search, and retrieval operations.
from app.api.document_api import router as document_router


# Import the router object from chat_api.py.
# This router contains chat-related API endpoints.
# We are using the alias "chat_router" for clarity.
from app.api.chat_api import router as chat_router


# Create the main FastAPI application instance.
# This object represents the entire application.
# All routes, middleware, and configurations are registered here.
app = FastAPI(

    # Set the title of the API.
    # This title will be displayed in Swagger UI and OpenAPI documentation.
    title="RAG Knowledge Assistant",

    # Define the application version.
    # Useful for tracking releases and future updates.
    version="1.0.0"
)


# Register the document router with the main FastAPI application.
# All endpoints defined in document_api.py become part of the application.
app.include_router(document_router)


# Register the chat router with the main FastAPI application.
# All endpoints defined in chat_api.py become active and accessible.
app.include_router(chat_router)


# Create a root endpoint.
# This endpoint is triggered when a client sends a GET request to "/".
@app.get("/")


# Define the handler function for the root endpoint.
# This function executes whenever the root URL is accessed.
def root():

    # Return a JSON response to the client.
    # This can be used as a health check endpoint.
    return {

        # Indicates that the application is running successfully.
        "status": "success",

        # A human-readable status message.
        "message": "RAG Knowledge Assistant Running"
    }









# This file serves as the entry point of the application.
# It creates the FastAPI application instance.
# It registers document-related routes.
# It registers chat-related routes.
# It provides a root endpoint for health checking.
# Uvicorn loads this file and starts the FastAPI server.
    
    