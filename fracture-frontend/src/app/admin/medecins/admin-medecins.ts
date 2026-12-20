import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { AdminSidebarComponent } from '../shared/admin-sidebar';
import { AdminService } from '../../services/admin.service';

@Component({
  selector: 'app-admin-medecins',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, AdminSidebarComponent],
  templateUrl: './admin-medecins.html',
  styleUrls: ['./admin-medecins.scss']
})
export class AdminMedecinsComponent implements OnInit {
  medecins: any[] = [];
  filtered: any[] = [];
  loading = true;
  search = '';
  deleteConfirmId: number | null = null;
  deleting = false;

  constructor(private adminService: AdminService, private cdr: ChangeDetectorRef) {}

  ngOnInit() { this.load(); }

  load() {
    this.loading = true;
    this.adminService.getMedecins().subscribe({
      next: (data) => {
        this.medecins = data || [];
        this.filtered = data || [];
        this.loading  = false;
        this.cdr.markForCheck();
      },
      error: () => { this.loading = false; this.cdr.markForCheck(); }
    });
  }

  applySearch() {
    const q = this.search.toLowerCase();
    this.filtered = this.medecins.filter(m =>
      m.full_name.toLowerCase().includes(q) ||
      m.email.toLowerCase().includes(q) ||
      (m.speciality || '').toLowerCase().includes(q)
    );
    this.cdr.markForCheck();
  }

  toggle(id: number) {
    this.adminService.toggleMedecin(id).subscribe({
      next: (res) => {
        const m = this.medecins.find(x => x.id === id);
        if (m) m.is_active = res.is_active;
        this.applySearch();
        this.cdr.markForCheck();
      }
    });
  }

  confirmDelete(id: number) { this.deleteConfirmId = id; this.cdr.markForCheck(); }
  cancelDelete()  { this.deleteConfirmId = null; this.cdr.markForCheck(); }

  deleteConfirmed() {
    if (!this.deleteConfirmId) return;
    this.deleting = true;
    this.adminService.deleteMedecin(this.deleteConfirmId).subscribe({
      next: () => {
        this.medecins = this.medecins.filter(m => m.id !== this.deleteConfirmId);
        this.filtered = this.filtered.filter(m => m.id !== this.deleteConfirmId);
        this.deleteConfirmId = null;
        this.deleting = false;
        this.cdr.markForCheck();
      },
      error: () => { this.deleting = false; this.cdr.markForCheck(); }
    });
  }

  formatDate(d: string): string {
    if (!d) return '—';
    return new Date(d).toLocaleDateString('fr-FR');
  }
}
