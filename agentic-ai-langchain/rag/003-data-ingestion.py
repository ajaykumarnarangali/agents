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

# doc = Document(
#     page_content="this is the main text content that I'm using to create RAG",
#     metadata={"source": "example.txt", "page": 1, "author": "AjayKumar N"},
# )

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

# print("Text File Chunks:")
# print(text_file_chunks)

# print("\nPDF File Chunks:")
# print(pdf_file_chunks)


# ----- Embedding ------

import numpy as np  # Handles numerical arrays and mathematical operations. Useful for working with embedding vectors.
import os
from sentence_transformers import (
    SentenceTransformer,
)  # Loads pretrained embedding models and converts text into numerical vectors.
import chromadb  # stores embedding vectors, original text, and metadata, and performs similarity searches.
from chromadb.config import Settings  # ChromaDB configuration module.
import uuid
from typing import List, Dict, Any, Tuple  # type hints from Python's typing module.
from sklearn.metrics.pairwise import (
    cosine_similarity,
)  # It is a mathematical function used to calculate the similarity between two vectors.
from pathlib import Path


class EmbeddingManager:

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self._load_model()

    def _load_model(self):
        try:
            print(f"Loading Embedding Model:{self.model_name}")

            self.model = SentenceTransformer(self.model_name)

            print("Embedding Model loaded successfully!")
            print(f"Embedding Dimensions: {self.model.get_embedding_dimension()}")
        except Exception as e:
            print(f"Error loading embedding model: {e}")
            raise

    def generate_embeddings(self, texts: List[str]) -> np.ndarray:

        if not self.model:
            print("Model is not loaded yet")

        print(f"Generating embeddings for {len(texts)} texts...")

        embeddings = self.model.encode(texts, show_progress_bar=True)

        print(f"Generated embeddings with shape: {embeddings.shape}")
        return embeddings


embedding_manager = EmbeddingManager()


class VectorStore:

    def __init__(
        self,
        collection_name: str = "pdf_documents",
        persist_directory: str = "./data/vector_store",
    ):

        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.client = None
        self.collection = None
        self._initialize_store()

    def _initialize_store(self):
        try:
            os.makedirs(self.persist_directory, exist_ok=True)
            self.client = chromadb.PersistentClient(path=self.persist_directory)

            self.collection = self.client.get_or_create_collection(
                name=self.collection_name,
                metadata={"description": "PDF document embedding for rag"},
            )
            print(f"Vector store initialized. Collection: {self.collection_name}")
            print(f"Existing document in collection {self.collection.count()}")

        except Exception as e:
            print(f"Error initialising chromadb: {e}")
            raise

    def add_documents(self, documents: List[Any], embeddings: np.ndarray):

        if len(documents) != len(embeddings):
            raise ValueError("Documents and embeddings count must match")

        # preparing for chormadb
        ids = []
        metadatas = []
        documents_text = []
        embeddings_list = []

        for i, (doc, embeddings) in enumerate(zip(documents, embeddings)):
            doc_id = f"doc_{uuid.uuid4().hex[:8]}_{i}"
            ids.append(doc_id)

            source = doc.metadata["source"]
            file_type = Path(source).suffix.lstrip(".").lower()

            metadata = dict(doc.metadata)
            metadata["doc_index"] = i
            metadata["file_type"] = file_type
            metadata["content_length"] = len(doc.page_content)
            metadatas.append(metadata)

            documents_text.append(doc.page_content)
            embeddings_list.append(embeddings.tolist())

        try:
            self.collection.add(
                ids=ids,
                embeddings=embeddings_list,
                metadatas=metadatas,
                documents=documents_text,
            )
            print(f"Successfully added {len(documents)} documents to vector store")
            print(f"Total documents in collection: {self.collection.count()}")
        except Exception as e:
            print(f"Error adding vector to vector store: {e}")
            raise


vector_store = VectorStore()

all_chunks = text_file_chunks + pdf_file_chunks
all_chunks_text_list = [
    chunk.page_content for chunk in all_chunks
]

all_embeddings=embedding_manager.generate_embeddings(all_chunks_text_list)
vector_store.add_documents(all_chunks,all_embeddings)

print(all_embeddings)
