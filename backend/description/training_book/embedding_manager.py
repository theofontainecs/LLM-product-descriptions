import numpy as np
import openai
import os
from typing import List
from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)

class EmbeddingManager:
    """Gestionnaire d'embeddings pour la recherche sémantique"""
    
    def __init__(self, model_type: str = "sentence-transformers"):
        """
        Initialize embedding manager
        
        Args:
            model_type: "openai" ou "sentence-transformers"
        """
        self.model_type = model_type
        
        if model_type == "openai":
            self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model_name = "text-embedding-3-small"
            self.embedding_dim = 1536
        elif model_type == "sentence-transformers":
            # Modèle multilingue plus petit et efficace
            self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
            self.embedding_dim = 384
        else:
            raise ValueError("model_type doit être 'openai' ou 'sentence-transformers'")
    
    def get_embedding(self, text: str) -> np.ndarray:
        """Génère l'embedding d'un texte"""
        try:
            if self.model_type == "openai":
                response = self.client.embeddings.create(
                    input=text,
                    model=self.model_name
                )
                return np.array(response.data[0].embedding, dtype=np.float32)
            else:
                embedding = self.model.encode(text, convert_to_numpy=True)
                return embedding.astype(np.float32)
        except Exception as e:
            logger.error(f"Erreur lors de la génération d'embedding: {e}")
            # Retourne un vecteur zéro en cas d'erreur
            return np.zeros(self.embedding_dim, dtype=np.float32)
    
    def get_embeddings_batch(self, texts: List[str]) -> np.ndarray:
        """Génère les embeddings d'une liste de textes"""
        try:
            if self.model_type == "openai":
                response = self.client.embeddings.create(
                    input=texts,
                    model=self.model_name
                )
                embeddings = [np.array(item.embedding, dtype=np.float32) for item in response.data]
                return np.vstack(embeddings)
            else:
                embeddings = self.model.encode(texts, convert_to_numpy=True)
                return embeddings.astype(np.float32)
        except Exception as e:
            logger.error(f"Erreur lors de la génération d'embeddings batch: {e}")
            # Retourne une matrice de vecteurs zéro en cas d'erreur
            return np.zeros((len(texts), self.embedding_dim), dtype=np.float32)
