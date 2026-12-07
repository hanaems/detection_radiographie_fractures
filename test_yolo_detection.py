"""
Test rapide YOLO pour vérifier les détections
"""
from ultralytics import YOLO
from PIL import Image
import sys

# Charger le modèle
print("📂 Chargement YOLO...")
model = YOLO("models/best.pt")
print("✅ Modèle chargé")

# Tester sur une image
if len(sys.argv) > 1:
    img_path = sys.argv[1]
else:
    print("Usage: python test_yolo_detection.py <chemin_image>")
    print("Test avec image par défaut si disponible...")
    img_path = "test_image.jpg"  # Tu peux mettre une image test

try:
    image = Image.open(img_path)
    print(f"\n📸 Analyse de: {img_path}")
    print(f"   Taille: {image.size}")
    
    # Lancer YOLO
    results = model(image, verbose=True)[0]
    boxes = results.boxes
    
    print(f"\n🎯 Détections: {len(boxes) if boxes else 0}")
    
    if boxes and len(boxes) > 0:
        print("\nDétails:")
        for i, box in enumerate(boxes):
            cls_id = int(box.cls[0])
            conf = float(box.conf[0]) * 100
            label = model.names[cls_id]
            x1, y1, x2, y2 = [int(v) for v in box.xyxy[0]]
            print(f"  {i+1}. {label} - Confiance: {conf:.1f}%")
            print(f"      Position: ({x1},{y1}) -> ({x2},{y2})")
    else:
        print("   Aucune détection !")
        print("\n💡 Raisons possibles:")
        print("   - Pas de fracture visible")
        print("   - Confiance trop faible (< seuil)")
        print("   - Image de mauvaise qualité")
        print("   - Modèle non entraîné sur ce type d'image")
        
except FileNotFoundError:
    print(f"❌ Image non trouvée: {img_path}")
    print("\nUsage: python test_yolo_detection.py chemin/vers/image.jpg")
except Exception as e:
    print(f"❌ Erreur: {e}")
