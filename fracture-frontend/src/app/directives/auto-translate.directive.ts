import { Directive, ElementRef, OnInit, OnDestroy, Renderer2 } from '@angular/core';
import { I18nService } from '../services/i18n.service';

/**
 * Directive qui traduit automatiquement le contenu textuel d'un élément
 * Usage: <div appAutoTranslate>Texte à traduire</div>
 */
@Directive({
  selector: '[appAutoTranslate]',
  standalone: true
})
export class AutoTranslateDirective implements OnInit, OnDestroy {
  private originalText: string = '';
  private languageChangeListener: any;

  constructor(
    private el: ElementRef,
    private renderer: Renderer2,
    private i18n: I18nService
  ) {}

  ngOnInit() {
    // Sauvegarder le texte original
    this.originalText = this.el.nativeElement.textContent?.trim() || '';
    
    // Traduire initialement
    this.translate();
    
    // Écouter les changements de langue
    this.languageChangeListener = () => {
      this.translate();
    };
    window.addEventListener('languagechange', this.languageChangeListener);
  }

  ngOnDestroy() {
    window.removeEventListener('languagechange', this.languageChangeListener);
  }

  private translate() {
    if (this.originalText) {
      // Essayer de trouver une clé de traduction correspondante
      const translated = this.findTranslation(this.originalText);
      if (translated !== this.originalText) {
        this.renderer.setProperty(this.el.nativeElement, 'textContent', translated);
      }
    }
  }

  private findTranslation(text: string): string {
    // Mapper les textes français vers les clés de traduction
    const textMap: { [key: string]: string } = {
      // Dashboard
      'Tableau de bord': 'DASHBOARD.TITLE',
      'Vue d\'ensemble de l\'activité et des statistiques': 'DASHBOARD.SUBTITLE',
      'Patients inscrits': 'DASHBOARD.STATS.PATIENTS',
      'Fractures traitées': 'DASHBOARD.STATS.FRACTURES',
      'Rendez-vous': 'DASHBOARD.STATS.APPOINTMENTS',
      'Suivis en cours': 'DASHBOARD.STATS.FOLLOWUPS',
      
      // Analyses
      'Nouvelle analyse IA': 'ANALYSES.TITLE',
      'Informations de l\'examen': 'ANALYSES.EXAM_INFO',
      'Patient': 'ANALYSES.PATIENT',
      'Partie du corps': 'ANALYSES.BODY_PART',
      'Lancer l\'analyse IA': 'ANALYSES.START_ANALYSIS',
      
      // Patients
      'Patients': 'PATIENTS.TITLE',
      'Gestion des dossiers patients': 'PATIENTS.SUBTITLE',
      'Nouveau patient': 'PATIENTS.ADD_PATIENT',
      
      // Historique
      'Historique': 'HISTORIQUE.TITLE',
      'Historique des examens et analyses': 'HISTORIQUE.SUBTITLE',
      
      // Profile
      'Mon profil': 'PROFILE.TITLE',
      'Gérez vos informations personnelles': 'PROFILE.SUBTITLE',
      'Prénom': 'PROFILE.FIRST_NAME',
      'Nom': 'PROFILE.LAST_NAME',
      'Email': 'PROFILE.EMAIL',
      'Téléphone': 'PROFILE.PHONE',
      'Spécialité': 'PROFILE.SPECIALTY',
      'Sauvegarder': 'PROFILE.SAVE',
      
      // Assistant
      'Assistant IA Médical': 'ASSISTANT.TITLE',
      'Posez vos questions médicales': 'ASSISTANT.SUBTITLE',
      
      // Commun
      'Fermer': 'COMMON.CLOSE',
      'Retour': 'COMMON.BACK',
      'Modifier': 'COMMON.EDIT',
      'Supprimer': 'COMMON.DELETE',
      'Annuler': 'COMMON.CANCEL',
    };

    const key = textMap[text];
    return key ? this.i18n.translate(key) : text;
  }
}
