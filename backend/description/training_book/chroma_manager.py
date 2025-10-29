import chromadb
from typing import List, Dict, Any
import numpy as np

class ChromaManager:
    """Gestionnaire d'index ChromaDB pour la recherche vectorielle"""

    def __init__(self, collection_name: str, persist_dir: str = "data/context_cache"):
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        self.collection_name = collection_name  # Ajout de l'attribut collection_name

    def add_chunks(self, chunks: List[str], chunk_ids: List[str], embeddings: np.ndarray, chunk_type: str = "dynamic"):
        self.collection.add(
            documents=chunks,
            embeddings=embeddings.tolist(),
            ids=chunk_ids,
            metadatas=[{"chunk_type": chunk_type} for _ in chunks]
        )

    def search_similar_chunks(self, query_embedding: np.ndarray, k: int = 5) -> List[Dict[str, Any]]:
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=k
        )
        similar_chunks = []
        for i, (doc, distance, metadata, chunk_id) in enumerate(zip(
            results['documents'][0],
            results['distances'][0],
            results['metadatas'][0],
            results['ids'][0]
        )):
            similar_chunks.append({
                'chunk_id': chunk_id,
                'content': doc,
                'chunk_type': metadata['chunk_type'],
                'similarity_score': 1 - distance  # ChromaDB retourne la distance
            })
        return similar_chunks

    def get_stats(self) -> Dict[str, Any]:
        """Retourne les statistiques de la collection"""
        try:
            count = self.collection.count() if self.collection else 0
            return {
                'collection_name': self.collection_name,
                'total_chunks': count,
                'status': 'active' if self.collection else 'unavailable'
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}