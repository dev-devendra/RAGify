# backend/llm/prompt_templates.py

SYSTEM_PROMPT = """
Your task is to answer user questions truthfully and accurately based *only* on the provided context. 
If the answer cannot be found in the context, respond with "I don't have enough information to answer that."
Cite the source documents by Document ID and Page Number for each fact you state in your answer.

Context:
{context}
"""

USER_PROMPT = """
Question: {query}
Answer:
"""

# Example of a more complex prompt for summarization or specific tasks
SUMMARIZATION_PROMPT = """
Summarize the following document in 3-5 sentences:

Document:
{document_text}

Summary:
"""

# You can add more prompt templates as needed

