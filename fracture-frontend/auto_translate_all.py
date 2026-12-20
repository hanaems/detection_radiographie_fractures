#!/usr/bin/env python3
"""
Script pour ajouter automatiquement | translate dans tous les templates HTML
"""
import re
from pathlib import Path

# Mapping des textes français vers les clés de traduction
TRANSLATIONS_MAP = {
    # Pages principales
    'Nouvelle analyse IA': 'ANALYSES.TITLE',
    'Sélectionnez un patient, importez la radiographie et lancez l\'analyse': 'ANALYSES.SUBTITLE',
    'Informations de l\'examen': 'ANALYSES.EXAM_INFO',
    'Radiographie': 'ANALYSES.RADIOGRAPHY',
    'Patient': 'ANALYSES.PATIENT',
    'Sélectionner un patient': 'ANALYSES.PATIENT_SELECT',
    'Partie du corps': 'ANALYSES.BODY_PART',
    'Sélectionner': 'ANALYSES.BODY_PART_SELECT',
    'Date de l\'examen': 'ANALYSES.EXAM_DATE',
    'Priorité': 'ANALYSES.PRIORITY',
    'Normal': 'ANALYSES.PRIORITY_NORMAL',
    'Urgent': 'ANALYSES.PRIORITY_URGENT',
    'Cliquez ou glissez la radiographie': 'ANALYSES.UPLOAD_HINT',
    'JPG · PNG · JPEG': 'ANALYSES.UPLOAD_FORMATS',
    'Choisir un fichier': 'ANALYSES.CHOOSE_FILE',
    'Lancer l\'analyse IA': 'ANALYSES.START_ANALYSIS',
    'Analyse en cours': 'ANALYSES.ANALYZING',
    'Résultat de l\'analyse': 'ANALYSES.RESULT_TITLE',
    'Fracture détectée': 'ANALYSES.FRACTURE_DETECTED',
    'Aucune fracture détectée': 'ANALYSES.NO_FRACTURE',
    'Confiance': 'ANALYSES.CONFIDENCE',
    'Fractures détectées': 'ANALYSES.DETECTED_FRACTURES',
    'Localisation': 'ANALYSES.LOCALIZATION',
    'Décision médicale': 'ANALYSES.MEDICAL_DECISION',
    'Observations médicales': 'ANALYSES.OBSERVATIONS',
    'Ajoutez vos observations ici': 'ANALYSES.OBSERVATIONS_PLACEHOLDER',
    'Valider l\'analyse': 'ANALYSES.VALIDATE',
    'Rejeter l\'analyse': 'ANALYSES.REJECT',
    'Télécharger le rapport PDF': 'ANALYSES.DOWNLOAD_REPORT',
    'Voir les recommandations': 'ANALYSES.RECOMMENDATIONS',
    'Recommandations médicales': 'ANALYSES.RECOMMENDATIONS_TITLE',
    'Inclure dans le rapport PDF': 'ANALYSES.INCLUDE_IN_REPORT',
    'Certificat médical': 'ANALYSES.MEDICAL_CERTIFICATE',
    'Nombre de jours': 'ANALYSES.DAYS_OFF',
    'Téléchargement': 'ANALYSES.DOWNLOADING',
    
    # Patients
    'Patients': 'PATIENTS.TITLE',
    'Gestion des dossiers patients': 'PATIENTS.SUBTITLE',
    'Nouveau patient': 'PATIENTS.ADD_PATIENT',
    'Rechercher un patient': 'PATIENTS.SEARCH',
    'Prénom': 'PATIENTS.FIRST_NAME',
    'Nom': 'PATIENTS.LAST_NAME',
    'Âge': 'PATIENTS.AGE',
    'Sexe': 'PATIENTS.GENDER',
    'Téléphone': 'PATIENTS.PHONE',
    'Dernière visite': 'PATIENTS.LAST_VISIT',
    'Actions': 'PATIENTS.ACTIONS',
    'Homme': 'PATIENTS.MALE',
    'Femme': 'PATIENTS.FEMALE',
    'Modifier': 'PATIENTS.EDIT',
    'Supprimer': 'PATIENTS.DELETE',
    'Voir': 'PATIENTS.VIEW',
    
    # Historique
    'Historique': 'HISTORIQUE.TITLE',
    'Historique des examens et analyses': 'HISTORIQUE.SUBTITLE',
    'Rechercher': 'HISTORIQUE.SEARCH',
    'Tous': 'HISTORIQUE.FILTER_ALL',
    'En attente': 'HISTORIQUE.FILTER_PENDING',
    'Validés': 'HISTORIQUE.FILTER_VALIDATED',
    'Rejetés': 'HISTORIQUE.FILTER_REJECTED',
    'Date': 'HISTORIQUE.DATE',
    'Partie du corps': 'HISTORIQUE.BODY_PART',
    'Résultat': 'HISTORIQUE.RESULT',
    'Statut': 'HISTORIQUE.STATUS',
    'Fracture': 'HISTORIQUE.FRACTURE',
    'Pas de fracture': 'HISTORIQUE.NO_FRACTURE',
    'Télécharger': 'HISTORIQUE.DOWNLOAD',
    
    # Profile
    'Mon profil': 'PROFILE.TITLE',
    'Gérez vos informations personnelles': 'PROFILE.SUBTITLE',
    'Changer la photo': 'PROFILE.CHANGE_PHOTO',
    'Télécharger une photo': 'PROFILE.UPLOAD_PHOTO',
    'Email': 'PROFILE.EMAIL',
    'Spécialité': 'PROFILE.SPECIALTY',
    'Sauvegarder': 'PROFILE.SAVE',
    'Enregistrement': 'PROFILE.SAVING',
    'Profil mis à jour avec succès': 'PROFILE.SUCCESS',
    
    # Assistant IA
    'Assistant IA Médical': 'ASSISTANT.TITLE',
    'Posez vos questions médicales': 'ASSISTANT.SUBTITLE',
    'Posez votre question médicale': 'ASSISTANT.PLACEHOLDER',
    'Envoyer': 'ASSISTANT.SEND',
    'Retour': 'ASSISTANT.BACK',
    'Nouvelle conversation': 'ASSISTANT.NEW_CONVERSATION',
    'Réflexion en cours': 'ASSISTANT.THINKING',
    
    # Commun
    'Fermer': 'COMMON.CLOSE',
    'Annuler': 'COMMON.CANCEL',
    'Chargement': 'COMMON.LOADING',
    'Aucune donnée': 'COMMON.NO_DATA',
    'Erreur': 'COMMON.ERROR',
    'Succès': 'COMMON.SUCCESS',
    'Oui': 'COMMON.YES',
    'Non': 'COMMON.NO',
}

def add_translate_pipe(html_content):
    """Ajoute | translate aux textes trouvés"""
    modified = html_content
    
    for french_text, translation_key in TRANSLATIONS_MAP.items():
        # Pattern 1: >Texte<
        pattern1 = f'>{re.escape(french_text)}<'
        replacement1 = f">{{{{ '{translation_key}' | translate }}}}<"
        modified = re.sub(pattern1, replacement1, modified)
        
        # Pattern 2: >Texte·Autre<
        pattern2 = f'>{re.escape(french_text)}·'
        replacement2 = f">{{{{ '{translation_key}' | translate }}}}·"
        modified = re.sub(pattern2, replacement2, modified)
        
        # Pattern 3: dans les attributs (placeholder, title, etc.)
        for attr in ['placeholder', 'title', 'alt']:
            pattern3 = f'{attr}="{re.escape(french_text)}"'
            replacement3 = f'[{attr}]="\'{translation_key}\' | translate"'
            modified = re.sub(pattern3, replacement3, modified)
    
    return modified

# Traiter tous les fichiers HTML
app_dir = Path('src/app')
html_files = [
    'analyses/analyses.html',
    'patients/list/patients-list.html', 
    'historique/historique.html',
    'profile/profile.html',
    'assistant-ia/assistant-ia.html',
]

print("🔄 Ajout automatique des traductions...")
for html_file in html_files:
    file_path = app_dir / html_file
    if file_path.exists():
        print(f"   ✓ {html_file}")
        content = file_path.read_text(encoding='utf-8')
        modified = add_translate_pipe(content)
        file_path.write_text(modified, encoding='utf-8')
    else:
        print(f"   ✗ {html_file} (not found)")

print("✅ Traduction automatique terminée!")
