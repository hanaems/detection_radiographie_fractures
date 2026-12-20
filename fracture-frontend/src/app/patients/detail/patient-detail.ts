import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { SidebarComponent } from '../../shared/sidebar/sidebar';
import { PatientService, Patient } from '../../services/patient.service';

@Component({
  selector: 'app-patient-detail',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, SidebarComponent],
  templateUrl: './patient-detail.html',
  styleUrls: ['./patient-detail.scss']
})
export class PatientDetailComponent implements OnInit {
  patient: Patient | null = null;
  loading = true;
  editing = false;
  saving = false;
  activeTab: 'dossier' | 'examens' = 'dossier';

  editData: Patient = { first_name: '', last_name: '' };

  statusLabels: Record<string, string> = {
    en_attente:       'En attente',
    en_analyse:       'En analyse',
    analyse_terminee: 'Analysé',
    en_validation:    'À valider',
    valide:           'Validé',
    rejete:           'Rejeté',
  };

  statusColors: Record<string, string> = {
    en_attente:       'badge-gray',
    en_analyse:       'badge-blue',
    analyse_terminee: 'badge-blue',
    en_validation:    'badge-orange',
    valide:           'badge-green',
    rejete:           'badge-red',
  };

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private patientService: PatientService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    this.loadPatient(id);
  }

  loadPatient(id: number) {
    this.loading = true;
    this.cdr.markForCheck();
    this.patientService.getPatient(id).subscribe({
      next: (data) => {
        this.patient = data;
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: () => {
        this.loading = false;
        this.cdr.markForCheck();
        this.router.navigate(['/patients']);
      }
    });
  }

  startEdit() {
    if (!this.patient) return;
    this.editData = { ...this.patient };
    this.editing = true;
  }

  cancelEdit() { this.editing = false; }

  saveEdit() {
    if (!this.patient?.id) return;
    this.saving = true;
    this.cdr.markForCheck();
    this.patientService.updatePatient(this.patient.id, this.editData).subscribe({
      next: (updated) => {
        this.patient = { ...this.patient, ...updated };
        this.editing = false;
        this.saving = false;
        this.cdr.markForCheck();
      },
      error: () => {
        this.saving = false;
        this.cdr.markForCheck();
      }
    });
  }

  newExamen() {
    this.router.navigate(['/examens/new'], { queryParams: { patient_id: this.patient?.id } });
  }

  viewExamen(id: number) {
    this.router.navigate(['/examens', id]);
  }

  getAge(dob: string | undefined): string {
    if (!dob) return '—';
    const diff = Date.now() - new Date(dob).getTime();
    return Math.floor(diff / (1000 * 60 * 60 * 24 * 365.25)) + ' ans';
  }

  formatDate(d: string | undefined): string {
    if (!d) return '—';
    return new Date(d).toLocaleDateString('fr-FR');
  }

  back() { this.router.navigate(['/patients']); }
}
