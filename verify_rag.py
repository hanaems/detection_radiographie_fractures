"""
Script de vérification du système RAG
"""
import os
import sys

print("🔍 VÉRIFICATION DU SYSTÈME RAG\n")
print("=" * 50)

# 1. Vérifier PDF
pdf_path = "docs/orthopaedic_trauma_extremity_fractures_id56_22_jun_2026.pdf"
if os.path.exists(pdf_path):
    size_mb = os.path.getsize(pdf_path) / (1024*1024)
    print(f"✅ PDF trouvé: {pdf_path}")
    print(f"   Taille: {size_mb:.2f} MB")
else:
    print(f"❌ PDF manquant: {pdf_path}")
    sys.exit(1)

# 2. Vérifier ChromaDB
chroma_path = "chroma_db"
if os.path.exists(chroma_path):
    print(f"✅ Base ChromaDB trouvée: {chroma_path}")
    
    # Compter les fichiers
    files = []
    for root, dirs, filenames in os.walk(chroma_path):
        files.extend(filenames)
    print(f"   Fichiers: {len(files)}")
else:
    print(f"❌ Base ChromaDB manquante: {chroma_path}")
    print("   Exécutez: python rag_setup.py")
    sys.exit(1)

# 3. Vérifier dépendances
print("\n📦 DÉPENDANCES:")
deps = {
    "chromadb": None,
    "sentence_transformers": None,
    "PyPDF2": None
}

for dep in deps.keys():
    try:
        __import__(dep)
        print(f"✅ {dep}")
    except ImportError:
        print(f"❌ {dep} (pip install {dep.lower()})")
        deps[dep] = False

if any(v is False for v in deps.values()):
    print("\n⚠️  Installez les dépendances manquantes")
    sys.exit(1)

# 4. Tester le service RAG
print("\n🧪 TEST DU SERVICE RAG:")
try:
    from rag_service import rag_service
    print("✅ rag_service importé")
    
    # Test basique
    result = rag_service.get_treatment(
        partie_corps="radius",
        fracture_detectee=True
    )
    print("✅ Génération de recommandation OK")
    print(f"\n📄 Extrait:\n{result[:200]}...")
    
except Exception as e:
    print(f"❌ Erreur: {e}")
    sys.exit(1)

# 5. Vérifier l'intégration dans app.py
print("\n🔧 INTÉGRATION BACKEND:")
try:
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.read()
        
    if "from rag_service import rag_service" in content:
        print("✅ Import RAG dans app.py")
    else:
        print("⚠️  Import RAG manquant dans app.py")
    
    if "traitement_recommande" in content:
        print("✅ Champ traitement_recommande ajouté")
    else:
        print("⚠️  Champ traitement_recommande manquant")
        
except Exception as e:
    print(f"⚠️  Impossible de vérifier app.py: {e}")

print("\n" + "=" * 50)
print("✅ SYSTÈME RAG PRÊT POUR TEST")
print("\nPour tester:")
print("1. Backend: python app.py")
print("2. Frontend: cd fracture-frontend && ng serve")
print("3. Créer une analyse avec une fracture du radius/tibia/fémur")
print("4. Vérifier l'affichage du traitement recommandé")
