# Import APIRouter from FastAPI.
# APIRouter is used to create a separate group of API endpoints.
# Here, we are creating chat-related routes separately from main.py.
from fastapi import APIRouter


# Import ChatRequest schema from app.models.schemas.
# ChatRequest defines the expected request body structure for chat APIs.
# Example fields can be:
# session_id, question, filename
from app.models.schemas import ChatRequest


# Import run_rag_graph function from rag_graph.py.
# This function runs the LangGraph-based RAG workflow.
# It handles the chatbot flow using graph nodes.
from app.graph.rag_graph import run_rag_graph


# Import APIRouter and Depends from FastAPI.
# APIRouter is already imported above, so importing it again is duplicate.
# Depends is used for dependency injection.
# Here, Depends will be used to check API key authentication.
from fastapi import APIRouter, Depends


# Import verify_api_key function.
# This function checks whether the request contains a valid API key or not.
# It protects secured endpoints from unauthorized access.
from app.utils.auth import verify_api_key


# Import get_answer function from chat_service.py.
# get_answer contains the normal/manual RAG chatbot logic.
# It retrieves relevant chunks, builds context, calls LLM, saves memory,
# and returns the final answer with sources.
from app.services.chat_service import get_answer


# Import memory-related functions from memory_service.py.
# These functions are used to manage chat history and sessions.
from app.memory.memory_service import (

    # get_history returns chat history for a specific session_id.
    get_history,

    # get_all_sessions returns all available chat sessions.
    get_all_sessions,

    # delete_session_history deletes chat history for one specific session.
    delete_session_history,

    # clear_all_history deletes all saved chat history.
    clear_all_history
)


# Create an APIRouter object.
# This router will contain all chat-related endpoints.
# Later, this router is included in the main FastAPI app using include_router().
router = APIRouter()







# Create POST /chat endpoint.
# This endpoint handles the normal/manual RAG chatbot flow.
# User sends session_id, question, and optional filename.
@router.post("/chat")
def chat(

    # request contains the user input data.
    # It follows the ChatRequest schema.
    # Example:
    # {
    #   "session_id": "auth_test",
    #   "question": "What is the leave application process?",
    #   "filename": "LEAVE POLICY 2025.pdf"
    # }
    request: ChatRequest,

    # This line adds API key authentication.
    # Depends(verify_api_key) means FastAPI will call verify_api_key first.
    # If API key is valid, the endpoint will continue.
    # If API key is invalid, the request will be rejected.
    # "_" means we do not need to use the returned value inside the function.
    _: bool = Depends(verify_api_key)
):

    # Call get_answer function from chat_service.py.
    # This function runs the normal RAG flow.
    # It takes session_id to maintain chat memory.
    # It takes question as the user query.
    # It takes filename to search inside a specific PDF if provided.
    result = get_answer(

        # Pass session_id from request to get_answer.
        # This helps store and retrieve conversation history.
        session_id=request.session_id,

        # Pass user question to get_answer.
        # This is the actual question asked by the user.
        question=request.question,

        # Pass filename to get_answer.
        # This tells the system which document should be searched.
        filename=request.filename
    )

    # Return the final result to the client.
    # Result usually contains answer, sources, and related metadata.
    return result


# Create GET /history/{session_id} endpoint.
# This endpoint returns chat history for a specific session.
# session_id is passed in the URL path.
# Example:
# GET /history/auth_test
@router.get("/history/{session_id}")
def history(

    # session_id is received from the URL.
    # It identifies which conversation history should be fetched.
    session_id: str
):

    # Return session_id and its related chat history.
    return {

        # Return the same session_id received from the request.
        "session_id": session_id,

        # Call get_history function to fetch messages for this session.
        # It returns previous user and assistant messages.
        "history": get_history(session_id)
    }


# Create GET /sessions endpoint.
# This endpoint returns all saved chat sessions.
@router.get("/sessions")
def sessions():

    # Return all session details.
    return {

        # get_all_sessions returns list of all chat sessions.
        # It can include session_id, message count, and last message time.
        "sessions": get_all_sessions()
    }


# Create DELETE /history/{session_id} endpoint.
# This endpoint deletes chat history for one specific session.
# Example:
# DELETE /history/auth_test
@router.delete("/history/{session_id}")
def delete_history(

    # session_id is received from the URL path.
    # This tells which session history should be deleted.
    session_id: str
):

    # Delete chat history for the given session_id.
    # delete_session_history performs the actual deletion from storage/database.
    return delete_session_history(session_id)


# Create DELETE /history endpoint.
# This endpoint deletes all stored chat history.
# Use this carefully because it clears every session.
@router.delete("/history")
def clear_history():

    # Call clear_all_history to delete all chat history.
    # It removes all saved conversations from memory/database.
    return clear_all_history()


# Create POST /chat/graph endpoint.
# This endpoint handles the LangGraph-based RAG chatbot flow.
# It works like /chat, but the internal workflow runs through graph nodes.
@router.post("/chat/graph")
def graph_chat(

    # request contains session_id, question, and filename.
    # It follows the same ChatRequest schema used in /chat.
    request: ChatRequest,

    # API key authentication is applied here also.
    # verify_api_key runs before the endpoint logic.
    # If the key is valid, request continues.
    # If invalid, FastAPI rejects the request.
    _: bool = Depends(verify_api_key)
):

    # Call run_rag_graph function.
    # This runs the LangGraph-based RAG workflow.
    # Typical graph flow:
    # Retrieve Node -> Memory Node -> Answer Node -> Save Memory Node -> Final Response
    result = run_rag_graph(

        # Pass session ID for conversation tracking.
        session_id=request.session_id,

        # Pass user question to the graph workflow.
        question=request.question,

        # Pass filename to restrict retrieval to a specific document if needed.
        filename=request.filename
    )

    # Return the final LangGraph RAG response to the client.
    return result

