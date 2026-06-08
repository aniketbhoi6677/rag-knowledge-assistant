from typing import TypedDict, Optional

import ollama
from langgraph.graph import StateGraph, END

from app.retriever.retriever import search_documents
from app.memory.memory_service import save_message, get_history
from dotenv import load_dotenv
import os

load_dotenv()


class RAGState(TypedDict):
    session_id: str
    question: str
    filename: Optional[str]
    context: str
    conversation_history: str
    answer: str
    sources: list


def retrieve_node(state: RAGState):

    search_result = search_documents(
        query=state["question"],
        filename=state.get("filename")
    )

    if not search_result["documents"] or not search_result["documents"][0]:
        return {
            "context": "",
            "sources": []
        }

    documents = search_result["documents"][0]
    context = "\n\n".join(documents)

    return {
        "context": context,
        "sources": search_result["metadatas"][0]
    }


def memory_node(state: RAGState):

    history = get_history(state["session_id"])

    conversation_history = ""

    for item in history[-6:]:
        conversation_history += f"{item['role']}: {item['message']}\n"

    return {
        "conversation_history": conversation_history
    }


def answer_node(state: RAGState):

    if not state["context"]:
        return {
            "answer": "No relevant document content found."
        }

    prompt = f"""
You are a helpful AI assistant.

Use previous conversation and document context to answer.

Previous Conversation:
{state["conversation_history"]}

Document Context:
{state["context"]}

Question:
{state["question"]}

Answer in simple language:
"""

    try:
        response = ollama.chat(
            model=os.getenv("OLLAMA_MODEL"),
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        answer = response["message"]["content"]

    except Exception as error:
        answer = f"LLM service failed. Please check if Ollama is running. Details: {str(error)}"

    return {
        "answer": answer
    }


def save_memory_node(state: RAGState):

    save_message(
        state["session_id"],
        "user",
        state["question"]
    )

    save_message(
        state["session_id"],
        "assistant",
        state["answer"]
    )

    return {}


graph_builder = StateGraph(RAGState)

graph_builder.add_node("retrieve", retrieve_node)
graph_builder.add_node("memory", memory_node)
graph_builder.add_node("answer", answer_node)
graph_builder.add_node("save_memory", save_memory_node)

graph_builder.set_entry_point("retrieve")

graph_builder.add_edge("retrieve", "memory")
graph_builder.add_edge("memory", "answer")
graph_builder.add_edge("answer", "save_memory")
graph_builder.add_edge("save_memory", END)

rag_graph = graph_builder.compile()


def run_rag_graph(
    session_id: str,
    question: str,
    filename: str = None
):

    result = rag_graph.invoke({
        "session_id": session_id,
        "question": question,
        "filename": filename,
        "context": "",
        "conversation_history": "",
        "answer": "",
        "sources": []
    })

    return {
        "answer": result["answer"],
        "sources": result["sources"]
    }