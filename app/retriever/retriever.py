# Import the ChromaDB collection object from chroma_store.py.
# This collection contains stored document chunks, embeddings, IDs, and metadata.
# It is used here to search relevant chunks from the vector database.
from app.vectorstore.chroma_store import collection


# Import get_embeddings function from embedding_model.py.
# This function converts text into vector embeddings.
# Here, it is used to convert the user query into an embedding.
from app.embeddings.embedding_model import get_embeddings


# Define a function named keyword_score.
# This function calculates a simple keyword matching score.
# It checks how many words from the query are present in the document text.
def keyword_score(text: str, query: str):

    # Convert the document text into lowercase.
    # This makes matching case-insensitive.
    # Example:
    # "Leave Policy" becomes "leave policy"
    text = text.lower()

    # Convert the query into lowercase and split it into words.
    # Example:
    # "Leave Application Process"
    # becomes ["leave", "application", "process"]
    query_words = query.lower().split()

    # Initialize score with 0.
    # This score will increase when query words are found in the text.
    score = 0

    # Loop through each word from the query.
    for word in query_words:

        # Check if the current query word exists inside the document text.
        # If yes, increase the score by 1.
        if word in text:

            # Increase keyword score by 1 for each matched word.
            score += 1

    # Return the final keyword score.
    # Higher score means more query words matched in the document text.
    return score


# Define a function named rerank_results.
# This function re-ranks ChromaDB search results.
# It combines semantic similarity score and keyword matching score.
def rerank_results(results, query: str):

    # Get retrieved documents from ChromaDB results.
    # ChromaDB returns documents in nested list format.
    # results["documents"][0] gives the list of retrieved chunks.
    documents = results["documents"][0]

    # Get metadata for each retrieved document chunk.
    # Metadata contains information like source filename and chunk index.
    metadatas = results["metadatas"][0]

    # Get distance values from ChromaDB results.
    # Distance represents how far the query vector is from the document vector.
    # Lower distance means better semantic match.
    distances = results["distances"][0]

    # Create an empty list to store re-ranked results.
    reranked = []

    # Loop through each retrieved document chunk.
    # enumerate gives both index and document.
    for index, document in enumerate(documents):

        # Convert ChromaDB distance into semantic score.
        # Lower distance should give higher score.
        # Formula:
        # semantic_score = 1 / (1 + distance)
        # Example:
        # distance = 0.2 -> score = 0.83
        # distance = 1.0 -> score = 0.50
        semantic_score = 1 / (1 + distances[index])

        # Calculate keyword matching score for current document chunk.
        # This checks how many query words are present in this chunk.
        keyword_match_score = keyword_score(document, query)

        # Calculate the final re-ranking score.
        # Semantic score gets 70% weight.
        # Keyword matching score gets 30% weight.
        # This is hybrid scoring:
        # semantic meaning + exact keyword matching.
        final_score = (semantic_score * 0.7) + (keyword_match_score * 0.3)

        # Add the document, metadata, and final score into reranked list.
        reranked.append({

            # Store the actual text chunk.
            "document": document,

            # Store metadata such as source filename and chunk index.
            "metadata": metadatas[index],

            # Store calculated final score.
            "score": final_score
        })

    # Sort the reranked list by score in descending order.
    # Highest score means most relevant result.
    reranked = sorted(
        reranked,

        # Sort using the "score" field of each dictionary.
        key=lambda x: x["score"],

        # reverse=True means highest score comes first.
        reverse=True
    )

    # Return only the top 3 most relevant chunks.
    # These chunks will be passed to the LLM as context.
    return reranked[:3]


# Define a function named search_documents.
# This is the main search function used by the chatbot.
# It takes the user query and optional filename.
def search_documents(query: str, filename: str = None):

    # Convert user query into an embedding vector.
    # get_embeddings([query]) returns a list containing one embedding.
    # [0] gets the first embedding.
    # .tolist() converts NumPy array into normal Python list.
    # ChromaDB requires embeddings in list format.
    query_embedding = get_embeddings([query])[0].tolist()

    # Check if filename is provided.
    # If filename is provided, search will happen only inside that document.
    if filename:

        # Query ChromaDB collection using query embedding.
        # n_results=10 means retrieve top 10 semantically similar chunks.
        # where={"source": filename} filters results by source document.
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=10,
            where={
                "source": filename
            }
        )

    # If filename is not provided,
    # search will happen across all stored documents.
    else:

        # Query ChromaDB without filename filter.
        # This retrieves top 10 similar chunks from the whole collection.
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=10
        )

    # Re-rank the retrieved top 10 results.
    # This combines semantic score and keyword score.
    # Final output will be top 3 best chunks.
    top_results = rerank_results(
        results=results,
        query=query
    )

    # Return results in a structured format.
    # This format is similar to ChromaDB output format.
    return {

        # Return top document chunks.
        # Nested list format is used:
        # [[chunk1, chunk2, chunk3]]
        "documents": [[item["document"] for item in top_results]],

        # Return metadata for each selected chunk.
        # Metadata tells source filename and chunk index.
        "metadatas": [[item["metadata"] for item in top_results]],

        # Return final re-ranking scores.
        # These scores show relevance after hybrid scoring.
        "scores": [[item["score"] for item in top_results]]
    }