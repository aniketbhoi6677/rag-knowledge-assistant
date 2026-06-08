def build_prompt(context: str, question: str):
    return f"""
You are a helpful AI assistant.

Use the below context to answer the user's question.

Context:
{context}

Question:
{question}

Answer in simple language:
"""