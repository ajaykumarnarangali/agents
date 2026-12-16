# LangChain Document – Basic Notes
# A LangChain Document is a standard data structure used to store text and its associated metadata together.

# It has two main fields:
# 1. page_content
# - Contains the actual text.
# - This is the content passed to the embedding model for vector generation.
# 2. metadata
# - Contains additional information about the content.
# - Stored as a Python dictionary.
# - Used for filtering, identification and tracking the source.

from langchain_core.documents import Document

doc = Document(
    page_content="this is the main text content that I'm using to create RAG",
    metadata={"source": "example.txt", "page": 1, "author": "AjayKumar N"},
)

print(doc)
