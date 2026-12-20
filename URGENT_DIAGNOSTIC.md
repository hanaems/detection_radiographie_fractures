# 🚨 DIAGNOSTIC URGENT - IA INVERSÉES

## Problème : Les IA se trompent

**Symptômes:**
- Image AVEC fracture → Dit "Pas de fracture"
- Image SANS fracture → Dit "Fracture détectée"

**Cause probable:** Les classes sont inversées dans le code

---

## 🔧 SOLUTION IMMÉDIATE

### Étape 1 : Tester pour confirmer

```bash
# Teste avec une image AVEC fracture claire
python test_efficientnet.py chemin/image_avec_fracture.jpg

# Teste avec une image SANS fracture
python test_efficientnet.py chemin/image_sans_fracture.jpg
```

Le script te dira si les classes sont inversées.

---

### Étape 2 : Corriger si inversé

**Dans `app.py` ligne 84**, remplacer :

```python
# AVANT (INCORRECT si inversé)
fractured = pred_idx == 0

# APRÈS (CORRECT)
fractured = pred_idx == 1  # Inverser 0 en 1
```

**OU inversement si l'autre sens :**

```python
# Si maintenant ça détecte à l'envers dans l'autre sens
fractured = pred_idx == 0  # Remettre comme avant
```

---

## 🧪 Test rapide sans script

**Regarde les probabilités** dans la console backend quand tu analyses :

```
Probabilité classe 0: 85.3%
Probabilité classe 1: 14.7%
```

**Si image AVEC fracture :**
- Classe 0 élevée (>80%) → Classe 0 = Fracture → `pred_idx == 0` ✅ CORRECT
- Classe 1 élevée (>80%) → Classe 1 = Fracture → `pred_idx == 1` ✅ CORRECT

**Si image SANS fracture :**
- Classe 0 élevée → Classe 0 = Normal → `pred_idx == 1` pour fracture ✅
- Classe 1 élevée → Classe 1 = Normal → `pred_idx == 0` pour fracture ✅

---

## ⚡ Correction rapide PROBABLE

Statistiquement, beaucoup de modèles sont entraînés avec :
- **Classe 0 = Normal**
- **Classe 1 = Fracture**

Donc la ligne devrait probablement être :

```python
fractured = pred_idx == 1  # Fracture si index 1
```

Au lieu de :

```python
fractured = pred_idx == 0  # Fracture si index 0 (peut-être faux)
```

---

## 📋 Checklist

1. ✅ Lancer `test_efficientnet.py` sur 2 images (avec/sans fracture)
2. ✅ Noter quelle classe est élevée pour chaque cas
3. ✅ Modifier `app.py` ligne 84 si nécessaire
4. ✅ Redémarrer backend
5. ✅ Tester à nouveau

---

## 🎯 Une fois corrigé

Je vais refaire **TOUTE** l'interface d'analyse pour qu'elle ressemble à ta maquette :
- Design propre avec fond blanc/violet
- Images côte à côte
- Suggestion RAG en card violette
- Badges "Confirmée" / "Standard"
- Section docteur recommandé
- Bouton télécharger rapport

Mais d'abord il faut **ABSOLUMENT** régler le problème des IA inversées !

---

**URGENT : Teste avec le script maintenant !**
