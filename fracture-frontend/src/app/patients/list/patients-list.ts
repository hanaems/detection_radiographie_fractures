import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { CustomTranslatePipe } from '../../pipes/translate.pipe';
import { SidebarComponent } from '../../shared/sidebar/sidebar';
import { TopbarComponent } from '../../shared/topbar/topbar';
import { PatientService, Patient } from '../../services/patient.service';

@Component({
  selector: 'app-patients-list',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, CustomTranslatePipe, SidebarComponent, TopbarComponent],
  templateUrl: './patients-list.html',
  styleUrls: ['./patients-list.scss']
})
export class PatientsListComponent implements OnInit {
  patients: Patient[] = [];
  filteredPatients: Patient[] = [];
  searchQuery = '';
  loading = true;
  showAddModal = false;
  submitting = false;
  deleteConfirmId: number | null = null;

  newPatient: Patient = {
    first_name: '', last_name: '',
    date_naissance: '', sexe: '',
    telephone: '', adresse: '', antecedents: ''
  };

  constructor(
    private patientService: PatientService,
    private router: Router,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() { this.loadPatients(); }

  loadPatients() {
    this.loading = true;
    this.cdr.markForCheck();
    this.patientService.getPatients().subscribe({
      next: (data) => {
        this.patients = data || [];
        this.filteredPatients = data || [];
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: (err) => {
        console.error('Erreur chargement patients:', err);
        this.patients = [];
        this.filteredPatients = [];
        this.loading = false;
        this.cdr.markForCheck();
      }
    });
  }

  search() {
    const q = this.searchQuery.toLowerCase();
    this.filteredPatients = this.patients.filter(p =>
      p.first_name.toLowerCase().includes(q) ||
      p.last_name.toLowerCase().includes(q) ||
      (p.telephone || '').includes(q)
    );
    this.cdr.markForCheck();
  }

  openAddModal() {
    this.newPatient = {
      first_name: '', last_name: '', date_naissance: '',
      sexe: '', telephone: '', adresse: '', antecedents: ''
    };
    this.showAddModal = true;
    this.cdr.markForCheck();
  }

  closeModal() {
    this.showAddModal = false;
    this.cdr.markForCheck();
  }

  submitPatient() {
    if (!this.newPatient.first_name || !this.newPatient.last_name) return;
    this.submitting = true;
    this.cdr.markForCheck();
    this.patientService.createPatient(this.newPatient).subscribe({
      next: (p) => {
        this.patients.unshift(p);
        this.filteredPatients = [...this.patients];
        this.showAddModal = false;
        this.submitting = false;
        this.cdr.markForCheck();
        this.router.navigate(['/patients', p.id]);
      },
      error: () => {
        this.submitting = false;
        this.cdr.markForCheck();
      }
    });
  }

  viewPatient(id: number) { this.router.navigate(['/patients', id]); }

  confirmDelete(id: number) {
    this.deleteConfirmId = id;
    this.cdr.markForCheck();
  }

  cancelDelete() {
    this.deleteConfirmId = null;
    this.cdr.markForCheck();
  }

  deletePatient() {
    if (!this.deleteConfirmId) return;
    this.patientService.deletePatient(this.deleteConfirmId).subscribe({
      next: () => {
        this.patients = this.patients.filter(p => p.id !== this.deleteConfirmId);
        this.filteredPatients = this.filteredPatients.filter(p => p.id !== this.deleteConfirmId);
        this.deleteConfirmId = null;
        this.cdr.markForCheck();
      }
    });
  }

  getAge(dob: string | undefined): string {
    if (!dob) return '—';
    const diff = Date.now() - new Date(dob).getTime();
    return Math.floor(diff / (1000 * 60 * 60 * 24 * 365.25)) + ' ans';
  }
}
