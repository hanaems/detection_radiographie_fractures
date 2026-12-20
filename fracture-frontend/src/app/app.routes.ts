import { Routes } from '@angular/router';
import { adminGuard } from './guards/admin.guard';

export const routes: Routes = [
  { path: '', redirectTo: '/auth/login', pathMatch: 'full' },
  { path: 'auth/login',    loadComponent: () => import('./auth/login/login').then(m => m.LoginComponent) },
  { path: 'auth/register', loadComponent: () => import('./auth/register/register').then(m => m.RegisterComponent) },
  { path: 'dashboard',     loadComponent: () => import('./dashboard/dashboard').then(m => m.DashboardComponent) },
  { path: 'profile',       loadComponent: () => import('./profile/profile').then(m => m.ProfileComponent) },
  { path: 'settings',      loadComponent: () => import('./settings/settings').then(m => m.SettingsComponent) },
  { path: 'patients',      loadComponent: () => import('./patients/list/patients-list').then(m => m.PatientsListComponent) },
  { path: 'patients/:id',  loadComponent: () => import('./patients/detail/patient-detail').then(m => m.PatientDetailComponent) },
  { path: 'analyses',      loadComponent: () => import('./analyses/analyses').then(m => m.AnalysesComponent) },
  { path: 'historique',    loadComponent: () => import('./historique/historique').then(m => m.HistoriqueComponent) },
  { path: 'examens/:id',   loadComponent: () => import('./examens/examen-detail').then(m => m.ExamenDetailComponent) },
  { path: 'assistant-ia',  loadComponent: () => import('./assistant-ia/assistant-ia').then(m => m.AssistantIaComponent) },

  // ── Espace Admin ──────────────────────────────────────────────────────────
  {
    path: 'admin/dashboard',
    canActivate: [adminGuard],
    loadComponent: () => import('./admin/dashboard/admin-dashboard').then(m => m.AdminDashboardComponent)
  },
  {
    path: 'admin/medecins',
    canActivate: [adminGuard],
    loadComponent: () => import('./admin/medecins/admin-medecins').then(m => m.AdminMedecinsComponent)
  },
  {
    path: 'admin/stats',
    canActivate: [adminGuard],
    loadComponent: () => import('./admin/stats/admin-stats').then(m => m.AdminStatsComponent)
  },
  {
    path: 'admin/logs',
    canActivate: [adminGuard],
    loadComponent: () => import('./admin/logs/admin-logs').then(m => m.AdminLogsComponent)
  },
];
