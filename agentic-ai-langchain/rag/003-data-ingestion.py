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

# create documemnt from single file
from langchain_community.document_loaders import TextLoader, DirectoryLoader

# loader = TextLoader("data/text_files/001-note.txt")
# docs = loader.load()

# Load all .txt files from the specified directory using TextLoader
# We can also Load all specified file types (e.g., .txt, .pdf, .md) from a directory using the appropriate loader
text_files_loader = DirectoryLoader(
    "data/text_files/", glob="*.txt", loader_cls=TextLoader
)
text_file_docs = text_files_loader.load()

# print(text_file_docs)

from langchain_community.document_loaders import PyMuPDFLoader, PyPDFLoader

pdf_files_loader = DirectoryLoader(
    "data/pdfs/", glob="*.pdf", loader_cls=PyMuPDFLoader, show_progress=False
)
pdf_file_docs = pdf_files_loader.load()

# file loading and parsing to document format completed
# Now need to do Data chunking

from langchain_text_splitters import RecursiveCharacterTextSplitter

text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)

text_file_chunks = text_splitter.split_documents(text_file_docs)
pdf_file_chunks = text_splitter.split_documents(pdf_file_docs)

print("Text File Chunks:")
print(text_file_chunks)

print("\nPDF File Chunks:")
print(pdf_file_chunks)
