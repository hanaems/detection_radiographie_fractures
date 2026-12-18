import os
import re
from pathlib import Path

# Dossier des composants
app_dir = Path('src/app')

# Fichiers HTML à analyser
html_files = list(app_dir.glob('**/*.html'))

print("=" * 80)
print("ANALYSE DES TRADUCTIONS")
print("=" * 80)

for html_file in html_files:
    if 'node_modules' in str(html_file):
        continue
    
    # Lire le contenu
    content = html_file.read_text(encoding='utf-8')
    
    # Chercher les textes en dur (heuristique simple)
    # Textes entre > et < qui ne sont pas des balises
    has_hard_coded = False
    
    # Vérifier si le fichier utilise déjà | translate
    uses_translate = '| translate' in content
    
    # Compter les occurrences de texte en dur français
    french_patterns = [
        r'>[\s]*[A-ZÀÉÈÊ][a-zàâäéèêëïîôùûüÿœç\s]+<',  # Phrases commençant par majuscule
        r'placeholder="[^{]',  # Placeholders sans binding
        r'<label>[^<{]+</label>',  # Labels
        r'<h[1-6]>[^<{]+</h',  # Titres
        r'<p>[^<{]+</p>',  # Paragraphes
        r'<button[^>]*>[^<{]+</button>',  # Boutons
    ]
    
    hard_coded_count = sum(len(re.findall(pattern, content)) for pattern in french_patterns)
    
    if hard_coded_count > 5:
        status = "❌ NON TRADUIT" if not uses_translate else "⚠️  PARTIELLEMENT TRADUIT"
        print(f"\n{status}: {html_file.relative_to(app_dir)}")
        print(f"   Textes en dur estimés: ~{hard_coded_count}")
        print(f"   Utilise translate: {'Oui' if uses_translate else 'Non'}")

print("\n" + "=" * 80)
print("FIN DE L'ANALYSE")
print("=" * 80)
