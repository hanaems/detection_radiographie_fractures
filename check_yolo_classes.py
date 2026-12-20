"""
Vérifier quelles classes YOLO connaît
"""
from ultralytics import YOLO

model = YOLO("models/best.pt")

print("🎯 Classes que YOLO peut détecter:")
print("=" * 50)
for idx, name in model.names.items():
    print(f"  {idx}: {name}")
print("=" * 50)
print(f"\nTotal: {len(model.names)} classes")
