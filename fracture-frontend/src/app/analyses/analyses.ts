import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule, Router, ActivatedRoute } from '@angular/router';
import { CustomTranslatePipe } from '../pipes/translate.pipe';
import { SidebarComponent } from '../shared/sidebar/sidebar';
import { TopbarComponent } from '../shared/topbar/topbar';
import { PatientService, Patient } from '../services/patient.service';
import { ExamenService } from '../services/examen.service';
import { ChatService } from '../services/chat.service';

type Step = 'form' | 'analyzing' | 'results' | 'validation' | 'done';

@Component({
  selector: 'app-analyses',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, CustomTranslatePipe, SidebarComponent, TopbarComponent],
  templateUrl: './analyses.html',
  styleUrls: ['./analyses.scss']
})
export class AnalysesComponent implements OnInit {

  // ── Étapes ──────────────────────────────────────────────────────────────
  step: Step = 'form';

  // ── Données formulaire ───────────────────────────────────────────────────
  patients: Patient[] = [];
  selectedPatientId: number | null = null;
  selectedPatient: Patient | null = null;
  partieCorps = '';
  dateExamen = new Date().toISOString().split('T')[0];
  urgent = false;
  selectedFile: File | null = null;
  imagePreview: string | null = null;

  // ── Résultats ────────────────────────────────────────────────────────────
  examenId: number | null = null;
  aiResult: any = null;
  imageOriginale = '';
  imageAnnotee   = '';
  imageGradcam   = '';
  ragRecommendations: string | null = null;
  showRecommendationsPopup = false;
  includeRecommendationsInPDF = false;

  // ── Certificat médical ───────────────────────────────────────────────────
  includeCertificat = false;
  nbJoursArret = 7;

  // ── Validation ───────────────────────────────────────────────────────────
  decision = '';
  fractureFinaleBool = true;
  typeCorrection = '';
  localisationCorrection = '';
  observations = '';
  saving = false;

  // ── PDF ──────────────────────────────────────────────────────────────────
  pdfUrl = '';

  parties = [
    'Poignet', 'Main / Doigts', 'Avant-bras', 'Coude',
    'Humérus', 'Épaule', 'Cheville', 'Pied', 'Tibia / Péroné',
    'Genou', 'Fémur', 'Hanche', 'Rachis', 'Côtes', 'Autre'
  ];

  constructor(
    private patientService: PatientService,
    private examenService: ExamenService,
    private chatService: ChatService,
    private router: Router,
    private route: ActivatedRoute,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    this.loadPatients();
    // Reprendre un examen depuis l'historique
    this.route.queryParams.subscribe(params => {
      if (params['examen_id']) {
        this.loadExamenForValidation(parseInt(params['examen_id']));
      }
    });
  }

  loadExamenForValidation(examenId: number) {
    this.examenService.getExamen(examenId).subscribe({
      next: (examen: any) => {
        this.examenId        = examen.id;
        this.imageOriginale  = examen.image_originale || '';
        this.imageAnnotee    = examen.image_annotee   || '';
        this.imageGradcam    = examen.image_gradcam   || '';
        this.partieCorps     = examen.partie_corps    || '';
        this.aiResult        = {
          efficientnet: {
            prediction:    examen.ai_result?.eff_prediction    || '',
            confidence:    examen.ai_result?.eff_confidence    || 0,
            prob_fracture: examen.ai_result?.eff_prob_fracture || 0,
            prob_normal:   examen.ai_result?.eff_prob_normal   || 0,
          },
          yolo: {
            nb_detections: examen.ai_result?.yolo_nb_detections || 0,
            has_fracture:  examen.ai_result?.yolo_has_fracture  || false,
            zones:         examen.ai_result?.yolo_detections    || [],
          },
          images: {
            originale: examen.image_originale || '',
            annotee:   examen.image_annotee   || '',
            gradcam:   examen.image_gradcam   || '',
          },
          agreement: examen.ai_result?.accord ?? true,
        };
        // Préremplir la validation
        this.fractureFinaleBool = examen.ai_result?.eff_prediction === 'Fracture';
        if (examen.ai_result?.yolo_detections?.length > 0) {
          this.typeCorrection         = examen.ai_result.yolo_detections[0].label;
          this.localisationCorrection = examen.partie_corps || '';
        }
        // Récupérer infos patient
        if (examen.patient_id) {
          this.patientService.getPatient(examen.patient_id).subscribe({
            next: (p: any) => {
              this.selectedPatient   = p;
              this.selectedPatientId = p.id;
              this.cdr.markForCheck();
            }
          });
        }
        this.step = 'results';
        this.cdr.markForCheck();
      },
      error: () => { this.router.navigate(['/historique']); }
    });
  }

  // ── Chargement patients ──────────────────────────────────────────────────
  loadPatients() {
    this.patientService.getPatients().subscribe({
      next: (data) => { this.patients = data || []; this.cdr.markForCheck(); },
      error: () => {}
    });
  }

  onPatientChange() {
    this.selectedPatient = this.patients.find(p => p.id === Number(this.selectedPatientId)) || null;
    this.cdr.markForCheck();
  }

  // ── Upload image ─────────────────────────────────────────────────────────
  onFileSelected(event: any) {
    const file = event.target.files[0];
    if (!file) return;
    this.selectedFile = file;
    const reader = new FileReader();
    reader.onload = (e: any) => {
      this.imagePreview = e.target.result;
      this.cdr.markForCheck();
    };
    reader.readAsDataURL(file);
  }

  onDrop(event: DragEvent) {
    event.preventDefault();
    const file = event.dataTransfer?.files[0];
    if (file) { this.selectedFile = file; this.onFileSelected({ target: { files: [file] } }); }
  }

  onDragOver(event: DragEvent) { event.preventDefault(); }

  // ── Lancer l'analyse ─────────────────────────────────────────────────────
  canAnalyze(): boolean {
    return !!this.selectedPatientId && !!this.selectedFile;
  }

  async startAnalysis() {
    if (!this.canAnalyze()) return;
    this.step = 'analyzing';
    this.cdr.markForCheck();

    // 1. Créer l'examen
    this.examenService.createExamen({
      patient_id: Number(this.selectedPatientId),
      partie_corps: this.partieCorps || 'Non précisé',
      date_examen: this.dateExamen,
      urgent: this.urgent
    }).subscribe({
      next: (examen) => {
        this.examenId = examen.id!;
        // 2. Analyser
        this.examenService.analyzeExamen(this.examenId, this.selectedFile!).subscribe({
          next: (result) => {
            this.aiResult       = result;
            this.imageOriginale  = result.images.originale;
            this.imageAnnotee    = result.images.annotee;
            this.imageGradcam    = result.images.gradcam || result.images.originale;
            this.ragRecommendations = result.rag?.recommendations || null;
            // Préremplir la validation
            this.fractureFinaleBool = result.efficientnet.prediction === 'Fracture';
            if (result.yolo.zones?.length > 0) {
              this.typeCorrection       = result.yolo.zones[0].label;
              this.localisationCorrection = this.partieCorps;
            }
            this.step = 'results';
            this.cdr.markForCheck();
          },
          error: () => {
            this.step = 'form';
            alert('❌ Image non valide : veuillez importer une radiographie osseuse (image en niveaux de gris).');
            this.cdr.markForCheck();
          }
        });
      },
      error: () => { this.step = 'form'; this.cdr.markForCheck(); }
    });
  }

  // ── Validation ───────────────────────────────────────────────────────────
  rejectAndSubmit() {
    this.decision = 'rejete';
    this.cdr.markForCheck();
  }

  confirmReject() {
    this.fractureFinaleBool = false;
    this.saving = true;
    this.cdr.markForCheck();
    this.examenService.validateExamen(this.examenId!, {
      decision: 'rejete',
      fracture_finale: false,
      observations: 'Image non concluante — rejeté par le médecin.',
    }).subscribe({
      next: () => {
        this.pdfUrl = this.examenService.getRapportUrl(this.examenId!);
        this.saving = false;
        this.step   = 'done';
        this.cdr.markForCheck();
      },
      error: () => { this.saving = false; this.cdr.markForCheck(); }
    });
  }

  cancelReject() {
    this.decision = '';
    this.cdr.markForCheck();
  }

  goToValidation() { this.step = 'validation'; this.decision = ''; this.cdr.markForCheck(); }
  backToResults()  { this.step = 'results';    this.cdr.markForCheck(); }

  submitValidation() {
    if (!this.examenId) return;
    this.saving = true;
    this.cdr.markForCheck();

    this.examenService.validateExamen(this.examenId, {
      decision:        this.decision,
      fracture_finale: this.decision === 'rejete' ? false : this.fractureFinaleBool,
      type_fracture:   this.typeCorrection   || undefined,
      localisation:    this.localisationCorrection || undefined,
      observations:    this.observations     || undefined,
      include_recommendations: this.includeRecommendationsInPDF,
    }).subscribe({
      next: () => {
        this.pdfUrl = this.examenService.getRapportUrl(this.examenId!);
        this.saving = false;
        this.step   = 'done';
        this.cdr.markForCheck();
      },
      error: () => { this.saving = false; this.cdr.markForCheck(); }
    });
  }

  // ── ZOOM LIGHTBOX ────────────────────────────────────────────────────────
  zoomSrc   = '';
  zoomTitle = '';
  zoomLevel = 1;

  openZoom(src: string, title: string) {
    this.zoomSrc   = src;
    this.zoomTitle = title;
    this.zoomLevel = 1;
    this.cdr.markForCheck();
  }
  closeZoom()  { this.zoomSrc = ''; this.zoomLevel = 1; this.cdr.markForCheck(); }
  zoomIn()     { this.zoomLevel = Math.min(this.zoomLevel + 0.5, 4); this.cdr.markForCheck(); }
  zoomOut()    { this.zoomLevel = Math.max(this.zoomLevel - 0.5, 1); this.cdr.markForCheck(); }
  resetZoom()  { this.zoomLevel = 1; this.cdr.markForCheck(); }
  toggleZoom() { this.zoomLevel = this.zoomLevel > 1 ? 1 : 2; this.cdr.markForCheck(); }
  onWheel(e: WheelEvent) {
    e.preventDefault();
    if (e.deltaY < 0) this.zoomIn(); else this.zoomOut();
  }
  downloadPDF() {
    if (!this.examenId) {
      alert('Erreur: Aucun examen disponible');
      return;
    }
    
    console.log('Téléchargement PDF pour examen:', this.examenId);
    
    // 1. Télécharger le rapport principal
    this.examenService.downloadRapport(this.examenId).subscribe({
      next: (blob) => {
        console.log('PDF rapport reçu, taille:', blob.size);
        
        if (blob.size === 0) {
          alert('Erreur: Le PDF est vide');
          return;
        }
        
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `rapport_examen_${this.examenId}_${Date.now()}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(() => URL.revokeObjectURL(url), 100);
        
        // 2. Si certificat coché, le télécharger aussi
        if (this.includeCertificat) {
          setTimeout(() => {
            this.downloadCertificat();
          }, 500);
        }
      },
      error: (err) => {
        console.error('Erreur téléchargement PDF:', err);
        alert('Erreur lors du téléchargement du rapport PDF');
      }
    });
  }

  // ── Télécharger certificat médical ────────────────────────────────────────
  downloadCertificat() {
    if (!this.examenId) return;
    
    console.log('Téléchargement certificat pour examen:', this.examenId, 'nb jours:', this.nbJoursArret);
    
    this.examenService.downloadCertificat(this.examenId, this.nbJoursArret).subscribe({
      next: (blob) => {
        console.log('Certificat reçu, taille:', blob.size);
        
        if (blob.size === 0) {
          alert('Erreur: Le certificat est vide');
          return;
        }
        
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `certificat_medical_${this.examenId}_${Date.now()}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(() => URL.revokeObjectURL(url), 100);
      },
      error: (err) => {
        console.error('Erreur téléchargement certificat:', err);
        alert('Erreur lors du téléchargement du certificat médical');
      }
    });
  }

  // ── Nouvelle analyse ─────────────────────────────────────────────────────
  reset() {
    this.step = 'form';
    this.selectedPatientId = null;
    this.selectedPatient   = null;
    this.partieCorps       = '';
    this.dateExamen        = new Date().toISOString().split('T')[0];
    this.urgent            = false;
    this.selectedFile      = null;
    this.imagePreview      = null;
    this.aiResult          = null;
    this.examenId          = null;
    this.imageOriginale    = '';
    this.imageAnnotee      = '';
    this.imageGradcam      = '';
    this.ragRecommendations = null;
    this.showRecommendationsPopup = false;
    this.includeRecommendationsInPDF = false;
    this.decision          = '';
    this.observations      = '';
    this.typeCorrection    = '';
    this.localisationCorrection = '';
    this.cdr.markForCheck();
  }

  // ── Helpers ──────────────────────────────────────────────────────────────
  getAge(dob: string | undefined): string {
    if (!dob) return '';
    const diff = Date.now() - new Date(dob).getTime();
    return Math.floor(diff / (1000*60*60*24*365.25)) + ' ans';
  }

  // ── Modal Recommandations ────────────────────────────────────────────────
  showRecommendationsModal() {
    this.showRecommendationsPopup = true;
  }

  closeRecommendationsModal() {
    this.showRecommendationsPopup = false;
  }

  // ── Chat avec Assistant IA ───────────────────────────────────────────────
  chatWithAssistant() {
    if (!this.examenId) {
      alert('Aucun examen disponible');
      return;
    }

    const userId = parseInt(localStorage.getItem('userId') || '0');
    
    this.chatService.analyzeWithContext(userId, {
      examen_id: this.examenId,
      question: 'Peux-tu analyser cette radiographie et me donner ton interprétation médicale en détail ?'
    }).subscribe({
      next: (response) => {
        // Rediriger vers l'assistant avec la conversation créée ET l'examen ID pour le retour
        this.router.navigate(['/assistant-ia'], { 
          queryParams: { 
            conversationId: response.conversation_id,
            examenId: this.examenId
          }
        });
      },
      error: (err) => {
        console.error('Erreur chat:', err);
        alert('Erreur lors de la création de la conversation avec l\'assistant IA');
      }
    });
  }
}
