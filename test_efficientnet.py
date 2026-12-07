"""
Test EfficientNet pour vérifier l'ordre des classes
"""
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import sys

# Charger le modèle
class BoneFractureClassifier(nn.Module):
    def __init__(self):
        super().__init__()
        backbone = models.efficientnet_b0(weights=None)
        self.features   = backbone.features
        self.avgpool    = nn.AdaptiveAvgPool2d(1)
        self.classifier = nn.Sequential(
            nn.Dropout(0.4), nn.Linear(1280, 256),
            nn.ReLU(),       nn.Dropout(0.2),
            nn.Linear(256, 2),
        )
    def forward(self, x):
        x = self.features(x); x = self.avgpool(x)
        return self.classifier(torch.flatten(x, 1))

print("📂 Chargement EfficientNet...")
model = BoneFractureClassifier()
ck = torch.load("models/best_model.pth", map_location="cpu")
model.load_state_dict(ck["model_state_dict"])
model.eval()
print("✅ Modèle chargé")

# Transformation
tf = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
])

# Test sur une image
if len(sys.argv) > 1:
    img_path = sys.argv[1]
    print(f"\n📸 Analyse: {img_path}")
    
    image = Image.open(img_path).convert("RGB")
    img_t = tf(image).unsqueeze(0)
    
    with torch.no_grad():
        out = model(img_t)
        probs = torch.nn.functional.softmax(out, dim=1).squeeze()
    
    pred_idx = int(torch.argmax(probs))
    prob_0 = float(probs[0]) * 100
    prob_1 = float(probs[1]) * 100
    
    print(f"\n📊 RÉSULTATS BRUTS:")
    print(f"   Probabilité classe 0: {prob_0:.2f}%")
    print(f"   Probabilité classe 1: {prob_1:.2f}%")
    print(f"   Index prédit: {pred_idx}")
    
    print(f"\n🔍 INTERPRÉTATION:")
    print(f"   Si classe 0 = Fracture → Verdict: {'FRACTURE' if pred_idx == 0 else 'NORMAL'}")
    print(f"   Si classe 0 = Normal   → Verdict: {'NORMAL' if pred_idx == 0 else 'FRACTURE'}")
    
    print(f"\n💡 TON IMAGE:")
    print(f"   Elle contient une fracture ? Compare avec le verdict ci-dessus")
    print(f"   Si inversé → il faut changer 'pred_idx == 0' en 'pred_idx == 1' dans app.py")
    
else:
    print("\n❌ Usage: python test_efficientnet.py chemin/image.jpg")
    print("\nTeste avec:")
    print("  - Une image AVEC fracture claire")
    print("  - Une image SANS fracture")
    print("\nCompare les résultats pour voir si les classes sont inversées")
