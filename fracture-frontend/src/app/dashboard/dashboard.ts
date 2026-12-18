import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { HttpClient } from '@angular/common/http';
import { CustomTranslatePipe } from '../pipes/translate.pipe';
import { I18nService } from '../services/i18n.service';
import { SidebarComponent } from '../shared/sidebar/sidebar';
import { TopbarComponent } from '../shared/topbar/topbar';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, CustomTranslatePipe, SidebarComponent, TopbarComponent],
  templateUrl: './dashboard.html',
  styleUrls: ['./dashboard.scss']
})
export class DashboardComponent implements OnInit {
  stats = {
    patientsInscrits: 0,
    fracturesTraitees: 0,
    rendezVous: 0,
    suivis: 0
  };

  recentPatients: any[] = [];
  upcomingAppointments: any[] = [];

  constructor(
    private http: HttpClient,
    private cdr: ChangeDetectorRef,
    public i18n: I18nService
  ) {
    // Écouter les changements de langue
    window.addEventListener('languagechange', () => {
      this.cdr.detectChanges();
    });
  }

  ngOnInit() {
    this.loadDashboardData();
  }

  loadDashboardData() {
    console.log('Chargement dashboard...');
    // Charger stats réelles depuis l'API
    this.http.get<any>('http://localhost:8000/api/dashboard/stats').subscribe({
      next: (data) => {
        console.log('Dashboard data reçue:', data);
        console.log('Stats:', data.stats);
        console.log('Recent patients:', data.recentPatients);
        
        this.stats = data.stats || this.stats;
        this.recentPatients = data.recentPatients || [];
        this.upcomingAppointments = data.upcomingAppointments || [];
        
        console.log('Stats après assignation:', this.stats);
        console.log('Patients après assignation:', this.recentPatients);
        
        // Force la détection des changements
        this.cdr.detectChanges();
      },
      error: (err) => {
        console.error('Erreur chargement dashboard:', err);
        // Continuer avec valeurs par défaut
      }
    });
  }
}
