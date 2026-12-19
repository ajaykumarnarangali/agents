import numpy as np  # Handles numerical arrays and mathematical operations. Useful for working with embedding vectors.
import os
from sentence_transformers import (
    SentenceTransformer,
)  # Loads pretrained embedding models and converts text into numerical vectors.
import chromadb  # stores embedding vectors, original text, and metadata, and performs similarity searches.
from chromadb.config import Settings  # ChromaDB configuration module.
from typing import List, Dict, Any, Tuple  # type hints from Python's typing module.
from sklearn.metrics.pairwise import (
    cosine_similarity,
)  # It is a mathematical function used to calculate the similarity between two vectors.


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


vector_store = VectorStore()


class RagRetrieval:

    def __init__(self, embedding_manager: EmbeddingManager, vector_store: VectorStore):

        self.embedding_manager = embedding_manager
        self.vector_store = vector_store

    """Retrieve the top-k most relevant document chunks from the vector store based on the user's query,
       filtering results by the minimum similarity score threshold."""

    def retrieve(
        self, query: str, top_k: int = 10, score_threshold: float = 0.0
    ) -> List[Dict[str, Any]]:

        query_embedding = self.embedding_manager.generate_embeddings([query])[0]

        try:
            results = self.vector_store.collection.query(
                query_embeddings=[query_embedding.tolist()], n_results=top_k
            )

            retrieved_docs = []

            if results['documents'] and results['documents'][0]:
                documents = results['documents'][0]
                metadatas = results['metadatas'][0]
                distances = results['distances'][0]
                ids = results['ids'][0]
               

                for i, (doc_id, document, metadata, distance) in enumerate(zip(ids, documents, metadatas, distances)):
                    # Convert distance to similarity score (ChromaDB uses cosine distance)
                    similarity_score = 1 - distance

                    # if similarity_score >= score_threshold:
                    retrieved_docs.append({
                                                'id': doc_id,
                                                'content': document,
                                                'metadata': metadata,
                                                'similarity_score': similarity_score,
                                                'distance': distance,
                                                'rank': i + 1
                                            })    

                print(f"Retrieved {len(retrieved_docs)} documents (after filtering)")
            else:
                print("No document found")

            return retrieved_docs
        except Exception as e:
            print(f"Error retrieving data from chromadb: {e}")
            raise

rag_retrieval=RagRetrieval(embedding_manager,vector_store)

# query = "List the backend, frontend, database, caching, messaging and infrastructure technologies used in MediConnect."
query = "What is the full name of the person whose resume is stored in the documents?"

matched_embeddings = rag_retrieval.retrieve(
    query,
    top_k=5,
    score_threshold=0.0
)

print(matched_embeddings)