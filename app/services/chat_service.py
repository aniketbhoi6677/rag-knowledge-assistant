# Import the ollama library.
# This library is used to communicate with the local Ollama server.
# Ollama runs local LLM models like llama3.
import ollama


# Import search_documents function from retriever.py.
# This function searches relevant document chunks from ChromaDB.
# It uses semantic search + keyword scoring + re-ranking.
from app.retriever.retriever import search_documents


# Import save_message and get_history from memory_service.py.
# save_message stores chat messages in memory/database.
# get_history fetches previous conversation history for a session.
from app.memory.memory_service import save_message, get_history


# Import load_dotenv from dotenv.
# This is used to load environment variables from the .env file.
from dotenv import load_dotenv


# Import logger from logger.py.
# Logger is used to record important application events and errors.
from app.utils.logger import logger


# Import os module.
# os is used here to read environment variables.
# Example: OLLAMA_MODEL from the .env file.
import os


# Load environment variables from the .env file.
# After this, os.getenv("OLLAMA_MODEL") can read the model name.
load_dotenv()


# Define the main chatbot function.
# This function handles the complete RAG answer generation flow.
#
# Parameters:
# session_id -> identifies the current chat session
# question -> user question
# filename -> optional document name; if provided, search happens inside that document
def get_answer(session_id: str, question: str, filename: str = None):

    # Log that a new chat request has been received.
    # This helps in debugging and monitoring API requests.
    # It records session_id and filename.
    logger.info(
        f"Chat request received | session_id={session_id} | filename={filename}"
    )

    # Search relevant document chunks using the retriever.
    # query=question means user question is used for searching.
    # filename=filename means search can be restricted to one PDF if provided.
    search_result = search_documents(
        query=question,
        filename=filename
    )

    # Check whether search returned any relevant documents.
    # search_result["documents"] checks if documents key has data.
    # search_result["documents"][0] checks if first result list is not empty.
    # If no relevant content is found, return an error response.
    if not search_result["documents"] or not search_result["documents"][0]:
        return {
            "status": "error",
            "message": "No relevant document content found"
        }

    # Get the top retrieved document chunks.
    # search_result["documents"] is in nested list format.
    # Example:
    # [["chunk1 text", "chunk2 text", "chunk3 text"]]
    # [0] extracts the inner list.
    documents = search_result["documents"][0]

    # Combine all retrieved chunks into one context string.
    # "\n\n" adds spacing between chunks.
    # This context will be sent to the LLM.
    context = "\n\n".join(documents)

    # Fetch previous chat history for this session.
    # This helps the chatbot understand follow-up questions.
    history = get_history(session_id)

    # Create an empty string to store formatted conversation history.
    conversation_history = ""

    # Take only the last 6 messages from history.
    # This prevents the prompt from becoming too large.
    # It keeps recent conversation context only.
    for item in history[-6:]:

        # Add each previous message to conversation_history.
        # item['role'] can be "user" or "assistant".
        # item['message'] contains the actual message text.
        conversation_history += f"{item['role']}: {item['message']}\n"

    # Create the final prompt for the LLM.
    # This prompt contains:
    # 1. System instruction
    # 2. Previous conversation history
    # 3. Retrieved document context
    # 4. Current user question
    # 5. Instruction to answer in simple language
    prompt = f"""
You are a helpful AI assistant.

Use previous conversation and document context to answer.

Previous Conversation:
{conversation_history}

Document Context:
{context}

Question:
{question}

Answer in simple language:
"""

    # Start a try block.
    # The Ollama call may fail if:
    # - Ollama server is not running
    # - Model is not available
    # - Network/local connection issue happens
    try:

        # Send the prompt to Ollama.
        # ollama.chat() calls the local LLM model.
        response = ollama.chat(

            # Read model name from .env file.
            # Example:
            # OLLAMA_MODEL=llama3
            model=os.getenv("OLLAMA_MODEL"),

            # Send messages to the LLM.
            # Ollama chat expects a list of messages.
            messages=[
                {
                    # Role is user because we are sending the full prompt as user input.
                    "role": "user",

                    # Content contains the complete prompt created above.
                    "content": prompt
                }
            ]
        )

        # Extract the answer text from Ollama response.
        # response["message"]["content"] contains the generated LLM answer.
        answer = response["message"]["content"]

    # Catch any error that happens during the Ollama call.
    except Exception as error:

        # Log the LLM failure.
        # This helps developers debug the real reason of failure.
        logger.error(
            f"LLM failed | session_id={session_id} | error={str(error)}"
        )

        # Return an error response instead of crashing the server.
        # This is professional error handling.
        return {
            "status": "error",
            "message": "LLM service failed. Please check if Ollama is running.",
            "details": str(error)
        }

    # Save the user's question in chat memory.
    # This allows future follow-up questions to use previous context.
    save_message(session_id, "user", question)

    # Save the assistant's generated answer in chat memory.
    # This completes the conversation history pair.
    save_message(session_id, "assistant", answer)

    # Log that the chat response was generated successfully.
    logger.info(
        f"Chat response generated | session_id={session_id}"
    )

    # Return the final response to the API/client.
    return {

        # The answer generated by the LLM.
        "answer": answer,

        # Return source metadata for the retrieved chunks.
        # This tells which document/chunk was used to generate the answer.
        "sources": search_result["metadatas"][0]
    }







#This service handles the complete RAG chatbot flow. It receives the user question, retrieves relevant chunks from ChromaDB, builds context using those chunks and recent chat history, sends the prompt to Llama3 through Ollama, saves the conversation, and returns the answer with source information.


#