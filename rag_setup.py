"""
RAG Setup - Système de recommandation de traitement
"""
import os
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

# Chemin du PDF
PDF_PATH = "docs/orthopaedic_trauma_extremity_fractures_id56_22_jun_2026.pdf"
CHROMA_DB_PATH = "./chroma_db"

def extract_pdf_text(pdf_path):
    """Extraire le texte du PDF"""
    print(f"📖 Lecture du PDF: {pdf_path}")
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    print(f"✅ {len(reader.pages)} pages extraites")
    return text

def create_chunks(text, chunk_size=500, overlap=50):
    """Découper le texte en chunks"""
    print(f"✂️  Découpage en chunks de {chunk_size} caractères...")
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += (chunk_size - overlap)
    print(f"✅ {len(chunks)} chunks créés")
    return chunks

def setup_rag():
    """Configuration complète du RAG"""
    
    # 1. Vérifier que le PDF existe
    if not os.path.exists(PDF_PATH):
        print(f"❌ ERREUR: Le PDF n'existe pas à {PDF_PATH}")
        print("👉 Place le PDF dans le dossier 'docs' avec le nom 'orthopaedic_trauma_extremity_fractures.pdf'")
        return
    
    # 2. Extraire texte du PDF
    text = extract_pdf_text(PDF_PATH)
    
    # 3. Créer chunks
    chunks = create_chunks(text)
    
    # 4. Charger modèle d'embedding multilingue
    print("🤖 Chargement du modèle d'embedding...")
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    
    # 5. Créer embeddings
    print("🔢 Création des embeddings...")
    embeddings = model.encode(chunks, show_progress_bar=True)
    
    # 6. Créer base ChromaDB
    print("💾 Création de la base vectorielle ChromaDB...")
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    
    # Supprimer collection existante si elle existe
    try:
        client.delete_collection("traitements")
    except:
        pass
    
    collection = client.create_collection("traitements")
    
    # 7. Ajouter dans ChromaDB
    print("📥 Indexation dans ChromaDB...")
    collection.add(
        documents=chunks,
        embeddings=embeddings.tolist(),
        ids=[f"chunk_{i}" for i in range(len(chunks))]
    )
    
    print("✅ RAG configuré avec succès!")
    print(f"📂 Base de données: {CHROMA_DB_PATH}")
    print(f"📊 Nombre de chunks indexés: {len(chunks)}")

if __name__ == "__main__":
    setup_rag()
