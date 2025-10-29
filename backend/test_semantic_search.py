"""
Script de test pour la recherche sémantique ChromaDB
"""

import sys
import os
from pathlib import Path

# Ajouter le répertoire backend au path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from description.training_book.context_manager import ContextManager
from description.training_book.embedding_manager import EmbeddingManager
from description.training_book.chroma_manager import ChromaManager

def test_semantic_search():
    """Test de la recherche sémantique avec ChromaDB"""
    
    print("🔍 Test de la recherche sémantique ChromaDB")
    print("=" * 50)
    
    # Initialiser le context manager avec ChromaDB activé
    context_manager = ContextManager(
        cache_dir="data/context_cache",
        use_chroma=True,
        embedding_model="sentence-transformers"
    )
    
    print("✅ ContextManager initialisé avec ChromaDB")
    
    # Vérifier s'il y a un PDF de training book disponible dans le dossier courant
    pdf_files = ["training_book.pdf"]  # Chemin par défaut pour le test

    if pdf_files:
        pdf_path = pdf_files[0]
        collection_name = pdf_path
        
        print(f"📄 PDF trouvé: {pdf_path}")
        print(f"📦 Collection: {collection_name}")
        
        # Extraire le contexte et créer l'index ChromaDB
        print("\n🔄 Extraction du contexte et création de l'index ChromaDB...")
        context_data = context_manager.extract_and_cache_context(str(pdf_path), collection_name)
        
        print(f"✅ Contexte extrait:")
        print(f"   - {len(context_data['static_chunks'])} chunks statiques")
        print(f"   - {len(context_data['search_chunks'])} chunks dynamiques")
        
        # Tester la recherche sémantique
        test_products = [
            "sac à main cuir",
            "chaussures sport",
            "parfum femme",
            "montre homme"
        ]
        
        print("\n🔍 Test de recherche sémantique:")
        print("-" * 30)
        
        for product in test_products:
            print(f"\n🏷️  Recherche pour: '{product}'")
            
            # Recherche avec ChromaDB
            relevant_context = context_manager.search_relevant_chunks(
                collection_name, product, keywords=[]
            )
            
            if relevant_context.strip():
                print("✅ Résultats trouvés")
                # Afficher les premières lignes pour aperçu
                lines = relevant_context.split('\n')[:50]
                for line in lines:
                    if line.strip():
                        print(f"   {line[:100]}...")
            else:
                print("❌ Aucun résultat trouvé")
    
    else:
        print("❌ Aucun PDF de training book trouvé dans data/context_cache/")
        print("   Veuillez placer un PDF de training book dans ce répertoire pour tester")
        
        # Test basique des composants
        print("\n🧪 Test basique des composants...")
        
        # Test EmbeddingManager
        embedding_manager = EmbeddingManager("sentence-transformers")
        test_text = "test embedding generation"
        embedding = embedding_manager.get_embedding(test_text)
        print(f"✅ EmbeddingManager: embedding généré de dimension {len(embedding)}")
        
        # Test ChromaManager
        chroma_manager = ChromaManager("test_collection")
        stats = chroma_manager.get_stats()
        print(f"✅ ChromaManager: stats = {stats}")

    print("\n" + "=" * 50)
    print("🎉 Test ChromaDB terminé!")

if __name__ == "__main__":
    test_semantic_search()
