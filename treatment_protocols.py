"""
Base de données des protocoles de traitement des fractures
Basé sur les recommandations HAS et protocoles hospitaliers français
"""

TREATMENT_PROTOCOLS = {
    "radius": {
        "nom": "Fracture du radius distal (Pouteau-Colles)",
        "traitement": """
🔹 ÉVALUATION INITIALE
   • Radiographies face + profil + incidence de Kapandji
   • Classification selon déplacement et stabilité
   • Examen neuro-vasculaire (nerf médian +++)

🔹 TRAITEMENT SELON GRAVITÉ

   📊 FRACTURE NON DÉPLACÉE / STABLE (traitement orthopédique):
   
   IMMOBILISATION:
   • Plâtre brachio-antébrachial 6 semaines
   • Coude 90°, poignet position neutre
   • Contrôle radio J8, J15, J30, J45
   
   ANTALGIQUES:
   • Paracétamol 1g x 4/jour pendant 7-10 jours
   • Tramadol LP 100mg x 2/jour si douleur intense (5-7 jours)
   
   ANTI-INFLAMMATOIRES:
   • Ibuprofène 400mg x 3/jour pendant 5 jours (au repas)
   • Kétoprofène LP 200mg x 1/jour alternative
   • Protection gastrique: Oméprazole 20mg le matin
   
   ANTI-ŒDÈME:
   • Élévation main au-dessus du cœur 48-72h
   • Glaçage 15min x 4-5/jour
   • Mobilisation doigts (serrer/desserrer poing)

   ⚠️ SURVEILLANCE DÉPLACEMENT SECONDAIRE:
   • Si déplacement à J8-J15 → INDICATION CHIRURGICALE
   
   ---
   
   🔴 FRACTURE DÉPLACÉE / INSTABLE (traitement chirurgical):
   
   CRITÈRES CHIRURGICAUX:
   • Déplacement dorsal >5mm ou >15° d'angulation
   • Fracture articulaire déplacée >2mm
   • Instabilité après réduction (perte de réduction)
   • Comminution dorsale importante
   • Fracture associée de l'ulna
   
   CHIRURGIE (en urgence différée <48-72h):
   • Technique de référence: Ostéosynthèse par plaque palmaire vissée
   • Alternative: Brochage percutané (patient âgé, peu demandeur)
   • Fixateur externe si fracture ouverte
   
   TRAITEMENT POST-OPÉRATOIRE:
   • Attelle amovible 3 semaines
   • Antalgiques: Paracétamol + Tramadol LP 100mg x 2/j (7 jours)
   • Mobilisation doigts immédiate
   • Rééducation précoce dès J15
   
   ANTIBIOPROPHYLAXIE:
   • Céfazoline 2g IV 30min avant incision
   • Pas de relais sauf fracture ouverte

🔹 RÉÉDUCATION
   • Orthopédique: Kinésithérapie J45 (15-20 séances)
   • Chirurgicale: Kinésithérapie J15 (20-25 séances)
   • Balnéothérapie efficace
   • Récupération: 3-6 mois

🔹 COMPLICATIONS À SURVEILLER
   • Algodystrophie (5-10% des cas)
   • Compression nerf médian (syndrome canal carpien)
   • Raideur articulaire
   • Cal vicieux (si orthopédique mal surveillé)

🔹 ARRÊT DE TRAVAIL
   • Orthopédique: 6-12 semaines
   • Chirurgical: 8-16 semaines
   • Selon main dominante et profession
""",
        "source": "HAS - Prise en charge des fractures du radius distal (2020)"
    },
    
    "tibia": {
        "nom": "Fracture de la diaphyse tibiale",
        "traitement": """
🔹 BILAN INITIAL URGENT
   • Recherche syndrome de loge (urgence chirurgicale!)
   • Évaluation neuro-vasculaire (pouls pédieux, tibial postérieur)
   • Radiographies face + profil jambe entière

🔹 IMMOBILISATION D'ATTENTE
   • Attelle cruro-pédieuse
   • Membre surélevé
   • Glaçage
   • Pas d'appui - béquilles obligatoires

🔹 TRAITEMENT MÉDICAMENTEUX

   ANTALGIQUES (Palier 2-3):
   • Tramadol LP 100mg x 2/jour pendant 7-10 jours
   • Si douleur intense: Morphine 10mg per os toutes les 4h
   • Paracétamol 1g x 4/jour en systématique
   
   ANTI-INFLAMMATOIRES (CONTRE-INDIQUÉS en phase aiguë):
   ⚠️ Risque de retard de consolidation osseuse
   
   ANTICOAGULATION PRÉVENTIVE:
   • Énoxaparine (Lovenox®) 4000 UI/j SC pendant immobilisation
   OU Rivaroxaban (Xarelto®) 10mg x 1/jour
   • Durée: selon immobilisation (minimum 6 semaines)
   
   SUPPLÉMENT CALCIQUE:
   • Calcium 1000mg + Vitamine D3 800 UI x 1/jour
   • Durée: pendant toute la consolidation (3-4 mois)

🔹 ORIENTATION CHIRURGICALE (quasi-systématique)
   • Enclouage centromédullaire en urgence différée (< 48h)
   • Ou fixation externe si fracture ouverte/lésions cutanées

🔹 CONSOLIDATION
   • Délai: 3-4 mois minimum
   • Contrôle radio mensuel
   • Reprise appui progressif selon cals osseux
   • Kinésithérapie précoce (mobilisation cheville/genou)

🔹 ARRÊT DE TRAVAIL
   • Minimum 3-4 mois (travail sédentaire)
   • 6-9 mois (travail physique)
""",
        "source": "SOFCOT - Fractures de jambe de l'adulte (2019)"
    },
    
    "femur": {
        "nom": "Fracture du col fémoral",
        "traitement": """
🔹 ⚠️ URGENCE CHIRURGICALE ABSOLUE
   • Chirurgie dans les 48h (idéalement 24h)
   • Risque de nécrose de la tête fémorale si retard
   • Hospitalisation immédiate en traumatologie

🔹 BILAN PRÉ-OPÉRATOIRE
   • Bilan biologique complet (NFS, coag, fonction rénale)
   • ECG, Radio thorax
   • Consultation anesthésie
   • Score ASA

🔹 TRAITEMENT MÉDICAMENTEUX PRÉ-OPÉRATOIRE

   ANTALGIQUES (Palier 3):
   • Morphine IV: 0.1mg/kg toutes les 4h
   • Paracétamol IV 1g x 4/jour
   
   ANTICOAGULATION:
   • Énoxaparine 4000 UI/j dès l'admission
   
   ANTIBIOPROPHYLAXIE CHIRURGICALE:
   • Céfazoline (Céfacidal®) 2g IV 30min avant incision

🔹 CHIRURGIE
   • Sujet jeune (<65 ans): Ostéosynthèse par vis
   • Sujet âgé (>65 ans): Prothèse de hanche (PTH)
   • Technique selon déplacement et terrain

🔹 TRAITEMENT POST-OPÉRATOIRE

   ANTALGIQUES:
   • Morphine PCA 24-48h puis relais per os
   • Paracétamol 1g x 4/jour systématique
   • Tramadol LP 100mg x 2/jour pendant 7-10 jours
   
   ANTICOAGULATION (ESSENTIELLE):
   • Rivaroxaban 10mg x 1/jour pendant 35 jours
   OU Énoxaparine 4000 UI/j pendant 4-6 semaines
   
   PRÉVENTION INFECTIONS:
   • Antibiothérapie 48h post-op
   • Pansements stériles quotidiens
   
   SUPPLÉMENT:
   • Calcium + Vitamine D (prévention ostéoporose)
   • Fer si anémie post-op

🔹 RÉÉDUCATION PRÉCOCE
   • Lever J1 post-op avec kinésithérapeute
   • Reprise appui selon chirurgie:
     - PTH: Appui total immédiat
     - Ostéosynthèse: Appui différé 6-12 semaines
   • Kinésithérapie intensive 4-6 semaines

🔹 ARRÊT DE TRAVAIL / RÉCUPÉRATION
   • Hospitalisation: 7-15 jours
   • Retour domicile ou rééducation
   • Arrêt travail: 3-6 mois minimum
""",
        "source": "HAS - Fracture du col du fémur (2021)"
    },
    
    "humerus": {
        "nom": "Fracture de l'humérus proximal",
        "traitement": """
🔹 BILAN LÉSIONNEL
   • Examen neuro-vasculaire (nerf axillaire +++)
   • Radiographies épaule face + profil
   • Scanner si fracture complexe

🔹 TRAITEMENT ORTHOPÉDIQUE (fractures non déplacées)
   
   IMMOBILISATION:
   • Écharpe coude au corps 3-4 semaines
   • Pas d'immobilisation prolongée (risque raideur)
   
   ANTALGIQUES:
   • Paracétamol 1g x 4/jour
   • Tramadol 50mg x 3/jour si besoin (5-7 jours)
   
   ANTI-INFLAMMATOIRES:
   • Kétoprofène 100mg x 2/jour pendant 5 jours (au repas)
   • + Oméprazole 20mg/j si terrain à risque
   
   DÉCONTRACTURANTS:
   • Thiocolchicoside (Coltramyl®) 8mg x 2/jour pendant 7 jours
   
   GLAÇAGE:
   • 15-20 minutes x 4-5/jour pendant 48-72h

🔹 TRAITEMENT CHIRURGICAL (si déplacée)
   • Ostéosynthèse par plaque ou clou
   • Prothèse inversée si sujet âgé + 4 fragments

🔹 RÉÉDUCATION FONCTIONNELLE PRÉCOCE
   • Mobilisation passive immédiate (auto-rééducation)
   • Kinésithérapie dès J15-J21
   • Récupération: 3-6 mois
   • Rééducation intensive: 20-30 séances

🔹 ARRÊT DE TRAVAIL
   • Bureau: 6-8 semaines
   • Travail manuel: 3-4 mois
""",
        "source": "SOFCOT - Fractures de l'épaule (2020)"
    },
    
    "cheville": {
        "nom": "Fracture de cheville (malléolaire)",
        "traitement": """
🔹 CLASSIFICATION ET BILAN
   • Classification Weber (A/B/C) détermine le traitement
   • Radiographies face + profil + mortaise (3 incidences obligatoires)
   • Recherche lésion ligamentaire associée
   • Évaluation neuro-vasculaire

🔹 TRAITEMENT SELON TYPE ET DÉPLACEMENT

   📊 WEBER A NON DÉPLACÉE (traitement orthopédique):

   IMMOBILISATION:
   • Botte plâtrée ou résine 6 semaines
   • Pas d'appui pendant 4-6 semaines (béquilles)
   • Contrôle radio J8, J15, J30
   
   ANTALGIQUES:
   • Paracétamol 1g x 4/jour pendant 7-10 jours
   • Tramadol 50mg x 3/jour si douleur intense (5 jours max)
   
   ANTI-INFLAMMATOIRES:
   • Ibuprofène 400mg x 3/jour pendant 5 jours (aux repas)
   • Protection gastrique: Oméprazole 20mg/j
   
   ANTICOAGULATION PRÉVENTIVE (ESSENTIELLE):
   • Énoxaparine (Lovenox®) 4000 UI/j SC
   • Pendant toute immobilisation (6 semaines minimum)
   • Surveillance phlébite: mollet chaud, douloureux
   
   ANTI-ŒDÈME:
   • Élévation jambe surélevée (au-dessus du cœur)
   • Glaçage 15min x 4/jour pendant 72h
   • Mobilisation orteils immédiate
   
   ---
   
   🔴 WEBER B-C OU DÉPLACÉE (traitement chirurgical):
   
   INDICATIONS CHIRURGICALES:
   • Déplacement >2mm
   • Instabilité de la mortaise
   • Weber B avec lésion deltoïdienne
   • Weber C (TOUJOURS chirurgical)
   • Fracture bi ou tri-malléolaire
   
   CHIRURGIE (urgence différée 48-72h):
   • Attente dégonflement cheville (risque nécrose cutanée)
   • Ostéosynthèse par plaque vissée malléole latérale
   • + vis malléole médiale si atteinte
   • + vissage/cerclage tibia postérieur si nécessaire
   
   TRAITEMENT POST-OPÉRATOIRE:
   • Botte résine 6 semaines
   • Appui selon chirurgien (souvent différé 4-6 semaines)
   • Antalgiques: Paracétamol 1g x 4/j + Tramadol 50mg x 3/j
   • Anticoagulation: Lovenox® 4000 UI/j pendant 6 semaines
   • Ablation matériel: 12-18 mois si gêne

🔹 RÉÉDUCATION
   • Mobilisation orteils immédiate (orthopédique et chirurgical)
   • Kinésithérapie après ablation botte
   • Orthopédique: 15-20 séances
   • Chirurgical: 20-25 séances
   • Reprise appui progressif 6-8 semaines
   • Proprioception ++++ (prévention entorses)
   • Récupération complète: 3-6 mois

🔹 COMPLICATIONS À SURVEILLER
   • Phlébite (douleur mollet, fièvre) → Urgence !
   • Algodystrophie (douleur, œdème persistant)
   • Raideur articulaire (prévention par rééducation)
   • Cal vicieux → boiterie séquellaire

🔹 ARRÊT DE TRAVAIL
   • Orthopédique bureau: 6-8 semaines
   • Chirurgical bureau: 8-12 semaines
   • Station debout prolongée: 3-4 mois
   • Travail physique: 4-6 mois
""",
        "source": "HAS - Fractures de cheville (2019)"
    },
    
    "clavicule": {
        "nom": "Fracture de la clavicule",
        "traitement": """
🔹 TRAITEMENT ORTHOPÉDIQUE (95% des cas)

   IMMOBILISATION:
   • Écharpe simple 3-4 semaines
   • Pas de bandage en 8 (inefficace et inconfortable)
   • Consolidation en 6-8 semaines
   
   ANTALGIQUES:
   • Paracétamol 1g x 4/jour pendant 10 jours
   • Tramadol 50mg x 3/jour si nécessaire (5 jours)
   
   ANTI-INFLAMMATOIRES:
   • Kétoprofène 100mg x 2/jour pendant 5 jours
   • Ibuprofène 400mg x 3/jour alternative
   • Au milieu des repas + protection gastrique si terrain
   
   MYORELAXANTS:
   • Thiocolchicoside 8mg x 2/jour pendant 7 jours
   
   CONSEILS:
   • Dormir en position semi-assise
   • Éviter mouvements brusques
   • Pas de port de charges

🔹 TRAITEMENT CHIRURGICAL (rare)
   Indications:
   • Déplacement important avec menace cutanée
   • Fracture ouverte
   • Polytraumatisé
   • Sportif de haut niveau
   → Ostéosynthèse par plaque ou clou

🔹 ÉVOLUTION ET CONSOLIDATION
   • Contrôle radio à 3 semaines et 6 semaines
   • Consolidation osseuse: 6-8 semaines
   • Cal osseux visible (bosse normale)
   • Remodelage progressif sur 1-2 ans

🔹 RÉÉDUCATION
   • Mobilisation douce dès J15
   • Auto-rééducation pendulaire
   • Kinésithérapie si raideur persistante
   • Reprise sport: 8-12 semaines

🔹 ARRÊT DE TRAVAIL
   • Travail sédentaire: 3-4 semaines
   • Travail manuel: 6-8 semaines
   • Port de charges lourdes: 3 mois
""",
        "source": "SOFCOT - Fracture de clavicule (2021)"
    },

    "main": {
        "nom": "Fracture de la main (métacarpien/phalange)",
        "traitement": """
🔹 BILAN LÉSIONNEL
   • Radiographies face + profil + oblique
   • Examen sensibilité et mobilité
   • Recherche plaie associée (fracture ouverte)

🔹 TRAITEMENT ORTHOPÉDIQUE

   IMMOBILISATION:
   • Attelle thermoformable ou syndactylie
   • Durée: 3-4 semaines selon localisation
   • Position intrinsèque plus (safe position)
   
   ANTALGIQUES:
   • Paracétamol 1g x 4/jour pendant 5-7 jours
   • Tramadol 50mg x 3/jour si nécessaire (3-5 jours)
   
   ANTI-INFLAMMATOIRES:
   • Ibuprofène 400mg x 3/jour pendant 5 jours
   • Prise au milieu des repas
   
   GLAÇAGE:
   • 15 minutes x 4-5/jour pendant 48h
   • Main surélevée (cœur)
   
   ANTIBIOTIQUES (si fracture ouverte):
   • Amoxicilline-Acide clavulanique 1g x 3/jour pendant 7 jours

🔹 MOBILISATION PRÉCOCE
   • Mobilisation doigts libres immédiate
   • Éviter raideur articulaire
   • Auto-rééducation dès J7-J10

🔹 CRITÈRES CHIRURGICAUX
   • Déplacement rotatoire
   • Fracture articulaire déplacée
   • Fracture ouverte souillée
   • Instabilité
   → Ostéosynthèse par broches ou plaque

🔹 RÉÉDUCATION
   • Kinésithérapie si raideur après ablation attelle
   • 10-15 séances
   • Balnéothérapie efficace
   • Récupération complète: 2-3 mois

🔹 ARRÊT DE TRAVAIL
   • Bureau: 3-4 semaines
   • Travail manuel: 6-8 semaines
   • Selon main dominante et profession
""",
        "source": "SFM - Fractures de la main (2020)"
    },

    "poignet": {
        "nom": "Fracture du poignet (radius distal - Pouteau-Colles)",
        "traitement": """
🔹 TRAITEMENT ORTHOPÉDIQUE

   RÉDUCTION:
   • Réduction sous anesthésie locale (lidocaïne intra-hématome)
   • Ou anesthésie loco-régionale (bloc axillaire)
   • Manœuvre de réduction selon déplacement
   
   IMMOBILISATION:
   • Plâtre brachio-antébrachial 6 semaines
   • Coude 90°, poignet neutre ou légère flexion
   • Contrôle radio post-réduction immédiat
   
   ANTALGIQUES:
   • Paracétamol 1g x 4/jour pendant 7-10 jours
   • Tramadol LP 100mg x 2/jour si douleur intense (5-7 jours)
   • Palier 3 si nécessaire les 48 premières heures
   
   ANTI-INFLAMMATOIRES:
   • Ibuprofène 400mg x 3/jour pendant 5 jours (au repas)
   • Kétoprofène LP 200mg x 1/jour alternative
   • Protection gastrique: Oméprazole 20mg le matin
   
   ANTI-ŒDÈME:
   • Élévation main au-dessus du cœur 48-72h
   • Glaçage 15min x 4-5/jour
   • Mobilisation doigts (serrer/desserrer poing)
   • Surveillance syndrome du canal carpien

🔹 SURVEILLANCE
   • Contrôle radio J8, J15, J30, J45
   • Vérifier absence déplacement secondaire
   • Si déplacement → indication chirurgicale

🔹 TRAITEMENT CHIRURGICAL (si instable)
   • Ostéosynthèse par plaque palmaire (technique de référence)
   • Brochage percutané si patient âgé

🔹 RÉÉDUCATION FONCTIONNELLE
   • Phase 1 (sous plâtre): Mobilisation doigts et coude
   • Phase 2 (après ablation plâtre J45):
     - Kinésithérapie intensive 15-20 séances
     - Récupération amplitude articulaire
     - Renforcement musculaire progressif
   • Balnéothérapie efficace
   • Récupération: 3-6 mois

🔹 COMPLICATIONS À SURVEILLER
   • Algodystrophie (douleur, œdème persistant)
   • Raideur articulaire (prévention par rééducation précoce)
   • Compression nerveuse (canal carpien)
   • Cal vicieux

🔹 ARRÊT DE TRAVAIL
   • Travail sédentaire: 6-8 semaines
   • Travail manuel léger: 8-12 semaines
   • Travail manuel lourd: 3-4 mois
   • Selon main dominante
""",
        "source": "HAS - Fracture de Pouteau-Colles (2020)"
    }
}


def get_treatment_recommendation(partie_corps: str, fracture_type: str = None) -> str:
    """
    Obtenir le protocole de traitement pour une fracture
    
    Args:
        partie_corps: Partie du corps (poignet, cheville, etc.)
        fracture_type: Type spécifique si connu
        
    Returns:
        Protocole de traitement détaillé
    """
    # Normalisation
    partie_lower = partie_corps.lower().strip()
    
    # Mapping des termes
    mapping = {
        "poignet": "poignet",
        "avant-bras": "radius",
        "radius": "radius",
        "tibia": "tibia",
        "jambe": "tibia",
        "fémur": "femur",
        "femur": "femur",
        "cuisse": "femur",
        "humérus": "humerus",
        "humerus": "humerus",
        "bras": "humerus",
        "cheville": "cheville",
        "clavicule": "clavicule",
        "épaule": "clavicule",
        "main": "main",
        "doigt": "main",
        "doigts": "main",
        "phalange": "main"
    }
    
    key = mapping.get(partie_lower)
    
    if key and key in TREATMENT_PROTOCOLS:
        protocol = TREATMENT_PROTOCOLS[key]
        
        # UNIQUEMENT le contenu médical réel - pas de blabla répétitif
        return protocol['traitement']
    else:
        # Protocole générique si partie du corps non reconnue
        return f"""
🔹 BILAN INITIAL
   • Radiographies standards (face + profil)
   • Examen clinique complet neuro-vasculaire

🔹 TRAITEMENT SYMPTOMATIQUE

   ANTALGIQUES:
   • Paracétamol 1g x 4/jour pendant 7 jours
   • Tramadol 50mg x 3/jour si douleur intense (5 jours max)
   
   IMMOBILISATION:
   • Selon localisation: attelle ou plâtre
   • Durée: 4-6 semaines en moyenne
   • Contrôle radiologique à J15 et J30

🔹 ORIENTATION SPÉCIALISÉE
   → Consultation chirurgien orthopédiste en urgence pour protocole spécifique
"""
