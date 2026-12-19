import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { AdminSidebarComponent } from '../shared/admin-sidebar';
import { AdminService } from '../../services/admin.service';

@Component({
  selector: 'app-admin-logs',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, AdminSidebarComponent],
  templateUrl: './admin-logs.html',
  styleUrls: ['./admin-logs.scss']
})
export class AdminLogsComponent implements OnInit {
  logs: any[]      = [];
  filtered: any[]  = [];
  loading = true;
  search  = '';

  actionLabels: Record<string, { label: string; color: string; icon: string }> = {
    login:             { label: 'Connexion',          color: 'blue',   icon: '🔑' },
    create_patient:    { label: 'Patient créé',       color: 'green',  icon: '👤' },
    analyze:           { label: 'Analyse lancée',     color: 'indigo', icon: '🔬' },
    validate:          { label: 'Examen validé',      color: 'green',  icon: '✅' },
    activate_doctor:   { label: 'Médecin activé',     color: 'green',  icon: '✔️' },
    deactivate_doctor: { label: 'Médecin désactivé',  color: 'orange', icon: '🚫' },
    delete_doctor:     { label: 'Médecin supprimé',   color: 'red',    icon: '🗑️' },
  };

  constructor(private adminService: AdminService, private cdr: ChangeDetectorRef) {}

  ngOnInit() {
    this.adminService.getLogs().subscribe({
      next: (data) => {
        this.logs     = data || [];
        this.filtered = data || [];
        this.loading  = false;
        this.cdr.markForCheck();
      },
      error: () => { this.loading = false; this.cdr.markForCheck(); }
    });
  }

  applySearch() {
    const q = this.search.toLowerCase();
    this.filtered = this.logs.filter(l =>
      l.action.toLowerCase().includes(q) ||
      (this.actionLabels[l.action]?.label || '').toLowerCase().includes(q)
    );
    this.cdr.markForCheck();
  }

  deleteLog(id: number) {
    this.adminService.deleteLog(id).subscribe({
      next: () => {
        this.logs     = this.logs.filter(l => l.id !== id);
        this.filtered = this.filtered.filter(l => l.id !== id);
        this.cdr.markForCheck();
      }
    });
  }

  clearAll() {
    if (!confirm('Vider tout le journal ? Cette action est irréversible.')) return;
    this.adminService.clearLogs().subscribe({
      next: () => {
        this.logs = []; this.filtered = [];
        this.cdr.markForCheck();
      }
    });
  }

  getInfo(action: string) {
    return this.actionLabels[action] || { label: action, color: 'gray', icon: '📋' };
  }

  formatDate(d: string): string {
    return new Date(d).toLocaleString('fr-FR');
  }
}
