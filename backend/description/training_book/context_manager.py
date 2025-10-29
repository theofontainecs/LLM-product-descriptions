import json
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
from .chunking import split_into_main_sections
from .extract_text import extract_text_from_pdf
from .embedding_manager import EmbeddingManager
from .chroma_manager import ChromaManager
from langchain.text_splitter import CharacterTextSplitter
import logging

logger = logging.getLogger(__name__)


class ContextManager:
    """Manage context (static for a collection and dynamic for an article) for product descriptions"""

    def __init__(self, cache_dir: str = "data/context_cache", use_chroma: bool = True,
                 embedding_model: str = "sentence-transformers"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.use_chroma = use_chroma
        
        if use_chroma:
            self.embedding_manager = EmbeddingManager(model_type=embedding_model)

    def extract_and_cache_context(self, pdf_path: str, collection_name: str) -> Dict:
        """
        Extract context from a PDF - the training book and cache it for a specific collection.
        """
        text = extract_text_from_pdf(pdf_path)
        sections = split_into_main_sections(text)

        # Static context (intro + 2 first sections) - aussi chunké maintenant
        section_keys = list(sections.keys())
        static_sections = {
            "intro": sections.get("Intro", ""),
            "section_1": sections.get(section_keys[1], "") if len(section_keys) > 1 else "",
            "section_2": sections.get(section_keys[2], "") if len(section_keys) > 2 else "",
        }

        # Chunker plus finement pour de meilleurs résultats
        splitter = CharacterTextSplitter(chunk_size=400, chunk_overlap=50)
        
        # Chunker la partie statique aussi
        static_chunks = {}
        static_chunk_texts = []
        static_chunk_ids = []
        
        for section_name, content in static_sections.items():
            if content.strip():
                chunks = splitter.split_text(content)
                for idx, chunk in enumerate(chunks):
                    chunk_id = f"static_{section_name}_chunk_{idx+1}"
                    static_chunks[chunk_id] = chunk
                    static_chunk_texts.append(chunk)
                    static_chunk_ids.append(chunk_id)

        # Dynamic context (sections 3 and onwards)
        search_chunks = {}
        dynamic_chunk_texts = []
        dynamic_chunk_ids = []
        
        for i, (key, content) in enumerate(sections.items()):
            if i >= 3 and content.strip():
                chunks = splitter.split_text(content)
                for idx, chunk in enumerate(chunks):
                    chunk_id = f"dynamic_{key}_chunk_{idx+1}"
                    search_chunks[chunk_id] = chunk
                    dynamic_chunk_texts.append(chunk)
                    dynamic_chunk_ids.append(chunk_id)

        context_data = {
            "collection_name": collection_name,
            "static_chunks": static_chunks,
            "search_chunks": search_chunks,
            "extracted_at": str(datetime.now()),
        }

        # Sauvegarder le cache JSON traditionnel
        cache_file = self.cache_dir / f"{collection_name}_context.json"
        with open(cache_file, "w", encoding="utf-8") as f:
            json.dump(context_data, f, ensure_ascii=False, indent=2)

        # Si ChromaDB est activé, créer l'index vectoriel
        if self.use_chroma:
            try:
                # Créer le gestionnaire ChromaDB pour cette collection
                chroma_manager = ChromaManager(
                    collection_name=collection_name,
                    persist_dir=str(self.cache_dir)
                )
                
                # Générer les embeddings pour les chunks statiques
                if static_chunk_texts:
                    static_embeddings = self.embedding_manager.get_embeddings_batch(static_chunk_texts)
                    chroma_manager.add_chunks(
                        static_chunk_texts, static_chunk_ids, static_embeddings, "static"
                    )
                
                # Générer les embeddings pour les chunks dynamiques
                if dynamic_chunk_texts:
                    dynamic_embeddings = self.embedding_manager.get_embeddings_batch(dynamic_chunk_texts)
                    chroma_manager.add_chunks(
                        dynamic_chunk_texts, dynamic_chunk_ids, dynamic_embeddings, "dynamic"
                    )
                
                logger.info(f"Index ChromaDB créé pour {collection_name}")
                
            except Exception as e:
                logger.error(f"Erreur lors de la création de l'index ChromaDB: {e}")
                # Continuer sans ChromaDB en cas d'erreur

        print(f"✅ Contexte extrait et mis en cache pour {collection_name}")
        return context_data

    def get_static_context(self, collection_name: str) -> str:
        cache_file = self.cache_dir / f"{collection_name}_context.json"
        if not cache_file.exists():
            return ""

        with open(cache_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Utiliser les chunks statiques au lieu de l'ancien format
        static_chunks = data.get("static_chunks", {})
        if not static_chunks:
            # Fallback vers l'ancien format si disponible
            static = data.get("static_context", {})
            context_text = f"""
        CONTEXTE COLLECTION {collection_name.upper()}:

        Introduction:
        {static.get("intro", "")}

        {static.get("section_1", "")}

        {static.get("section_2", "")}
        """.strip()
        else:
            # Nouveau format avec chunks
            context_text = f"CONTEXTE COLLECTION {collection_name.upper()}:\n\n"
            for chunk_id, chunk_content in static_chunks.items():
                context_text += f"{chunk_content}\n\n"

        return context_text

    def search_relevant_chunks(
        self, collection_name: str, product_name: str, keywords: List[str] = None
    ) -> str:
        """
        Search for relevant passages using ChromaDB or fallback to keyword search.
        """
        if self.use_chroma:
            return self._search_with_chroma(collection_name, product_name, keywords)
        else:
            return self._search_with_keywords(collection_name, product_name, keywords)
    
    def _search_with_chroma(self, collection_name: str, product_name: str, keywords: List[str] = None) -> str:
        """Recherche avec ChromaDB basée sur la similarité sémantique"""
        try:
            # Créer le gestionnaire ChromaDB pour cette collection
            chroma_manager = ChromaManager(
                collection_name=collection_name,
                persist_dir=str(self.cache_dir)
            )
            
            # Construire la requête de recherche
            search_query = product_name
            if keywords:
                search_query += " " + " ".join(keywords)
            
            # Générer l'embedding de la requête
            query_embedding = self.embedding_manager.get_embedding(search_query)
            
            # Rechercher les chunks les plus similaires (priorité aux dynamiques)
            similar_chunks = chroma_manager.search_similar_chunks(
                query_embedding, k=5
            )
            
            if not similar_chunks:
                logger.warning(f"Aucun chunk trouvé avec ChromaDB pour {collection_name}, utilisation de la recherche par mots-clés")
                return self._search_with_keywords(collection_name, product_name, keywords)
            
            # Formater les résultats
            passages_text = "\n\nPASSAGES SPÉCIFIQUES AU PRODUIT (CHROMATDB):\n"
            for chunk in similar_chunks:
                score = chunk['similarity_score']
                # Filtrer les chunks avec un score de similarité trop faible
                if score > 0.3:  # Seuil ajustable
                    passages_text += f"\n[Score: {score:.3f}] {chunk['chunk_id']}:\n{chunk['content']}\n"
            
            return passages_text
            
        except Exception as e:
            logger.error(f"Erreur lors de la recherche ChromaDB: {e}")
            # Fallback vers la recherche par mots-clés
            return self._search_with_keywords(collection_name, product_name, keywords)
    
    def _search_with_keywords(self, collection_name: str, product_name: str, keywords: List[str] = None) -> str:
        """Recherche traditionnelle par mots-clés (fallback)"""
        cache_file = self.cache_dir / f"{collection_name}_context.json"
        if not cache_file.exists():
            return ""

        with open(cache_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        search_chunks = data["search_chunks"]

        search_terms = [product_name.lower()]
        if keywords:
            search_terms.extend([k.lower() for k in keywords])

        relevant_passages = []

        for section_title, content in search_chunks.items():
            content_lower = content.lower()

            # Score de pertinence basé sur les occurrences des mots-clés
            relevance_score = 0
            for term in search_terms:
                relevance_score += content_lower.count(term)

            # Si le passage contient des mots-clés pertinents
            if relevance_score > 0:
                relevant_passages.append(
                    {
                        "section": section_title,
                        "content": content,
                        "score": relevance_score,
                    }
                )

        # Trier par pertinence et prendre les 2-3 plus pertinents
        relevant_passages.sort(key=lambda x: x["score"], reverse=True)
        top_passages = relevant_passages[:3]

        if not top_passages:
            return ""

        # Formatage des passages trouvés
        passages_text = "\n\nPASSAGES SPÉCIFIQUES AU PRODUIT (MOTS-CLÉS):\n"
        for passage in top_passages:
            passages_text += f"\n{passage['section']}:\n{passage['content']}\n"

        return passages_text

    def build_full_context(
        self, collection_name: str, product_name: str, keywords: List[str] = None
    ) -> str:
        """Build the context that will be given in the prompt for generating product descriptions : static + relevant passages"""
        static_context = self.get_static_context(collection_name)
        dynamic_context = self.search_relevant_chunks(
            collection_name, product_name, keywords
        )
        return static_context + dynamic_context
