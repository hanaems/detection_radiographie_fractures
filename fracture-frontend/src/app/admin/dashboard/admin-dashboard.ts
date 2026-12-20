import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { AdminSidebarComponent } from '../shared/admin-sidebar';
import { AdminService } from '../../services/admin.service';

@Component({
  selector: 'app-admin-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, AdminSidebarComponent],
  templateUrl: './admin-dashboard.html',
  styleUrls: ['./admin-dashboard.scss']
})
export class AdminDashboardComponent implements OnInit {
  stats: any = null;
  logs: any[] = [];
  loading = true;

  actionLabels: Record<string, string> = {
    login:             '🔑 Connexion',
    create_patient:    '👤 Patient créé',
    analyze:           '🔬 Analyse lancée',
    validate:          '✅ Examen validé',
    activate_doctor:   '✔️ Médecin activé',
    deactivate_doctor: '🚫 Médecin désactivé',
    delete_doctor:     '🗑️ Médecin supprimé',
  };

  constructor(private adminService: AdminService, private cdr: ChangeDetectorRef) {}

  ngOnInit() {
    this.adminService.getDashboard().subscribe({
      next: (data) => {
        this.stats  = data.stats;
        this.logs   = data.derniers_logs;
        this.loading = false;
        this.cdr.markForCheck();
      },
      error: () => { this.loading = false; this.cdr.markForCheck(); }
    });
  }

  getActionLabel(action: string): string {
    return this.actionLabels[action] || action;
  }

  formatDate(d: string): string {
    return new Date(d).toLocaleString('fr-FR');
  }
}
