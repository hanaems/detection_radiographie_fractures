"""
Test du RAG - Recherche de traitement
"""
from sentence_transformers import SentenceTransformer
import chromadb

# Charger modèle et base
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection("traitements")

# Test avec une fracture
query = "traitement fracture radius"
print(f"🔍 Question: {query}\n")

# Créer embedding de la query
query_embedding = model.encode([query])

# Chercher dans ChromaDB
results = collection.query(
    query_embeddings=query_embedding.tolist(),
    n_results=3
)

# Afficher résultats
print("📋 Résultats trouvés:\n")
for i, doc in enumerate(results['documents'][0], 1):
    print(f"--- Résultat {i} ---")
    print(doc[:300] + "...")
    print()
