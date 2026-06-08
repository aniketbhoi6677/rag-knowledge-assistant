# Import SentenceTransformer from the sentence_transformers library.
# SentenceTransformer is used to load pre-trained embedding models.
# These models convert text into numerical vector representations.
from sentence_transformers import SentenceTransformer


# Create/load the embedding model.
# "all-MiniLM-L6-v2" is a pre-trained sentence transformer model.
# This model is commonly used for semantic search.
# It converts text into 384-dimensional vectors.
model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


# Define a function named get_embeddings.
# This function receives texts as input.
# texts can be a list of strings.
# Example:
# [
#   "Leave policy rules",
#   "Paternity leave details"
# ]
def get_embeddings(texts):

    # Convert the input texts into vector embeddings.
    # model.encode(texts) takes text data and returns numerical vectors.
    # Each text will be converted into one vector.
    # These vectors capture the semantic meaning of the text.
    embeddings = model.encode(texts)

    # Return the generated embeddings.
    # These embeddings will be stored in ChromaDB
    # and later used for semantic search.
    return embeddings