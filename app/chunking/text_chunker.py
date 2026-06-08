# Import RecursiveCharacterTextSplitter from langchain_text_splitters.
# This class is used to split large text into smaller chunks.
# It tries to split text in a smart way by using characters, paragraphs, and sentences.
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Define a function named create_chunks.
# This function receives one input: text.
# text should be a string containing the full PDF/document text.
def create_chunks(text: str):

    # Create an object of RecursiveCharacterTextSplitter.
    # This object will handle the text splitting process.
    splitter = RecursiveCharacterTextSplitter(

        # chunk_size=500 means each chunk should be around 500 characters long.
        # This helps keep every chunk small enough for searching and LLM processing.
        chunk_size=500,

        # chunk_overlap=50 means 50 characters will overlap between two chunks.
        # Overlap helps maintain context between chunks.
        # Example:
        # Chunk 1 ends with some important sentence.
        # Chunk 2 will also include part of that sentence/context.
        chunk_overlap=50
    )

    # Split the full text into multiple smaller chunks.
    # The result will be a list of text chunks.
    # Example:
    # ["Chunk 1 text...", "Chunk 2 text...", "Chunk 3 text..."]
    chunks = splitter.split_text(text)

    # Return the list of chunks.
    # These chunks will be used for embeddings, vector storage, and retrieval.
    return chunks