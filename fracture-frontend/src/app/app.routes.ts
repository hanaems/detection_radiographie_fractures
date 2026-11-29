import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', redirectTo: '/auth/login', pathMatch: 'full' },
  { path: 'auth/login',    loadComponent: () => import('./auth/login/login').then(m => m.LoginComponent) },
  { path: 'auth/register', loadComponent: () => import('./auth/register/register').then(m => m.RegisterComponent) },
  { path: 'dashboard',     loadComponent: () => import('./dashboard/dashboard').then(m => m.DashboardComponent) },
  { path: 'profile',       loadComponent: () => import('./profile/profile').then(m => m.ProfileComponent) },
  { path: 'patients',      loadComponent: () => import('./patients/list/patients-list').then(m => m.PatientsListComponent) },
  { path: 'patients/:id',  loadComponent: () => import('./patients/detail/patient-detail').then(m => m.PatientDetailComponent) },
  { path: 'analyses',      loadComponent: () => import('./analyses/analyses').then(m => m.AnalysesComponent) },
  { path: 'historique',    loadComponent: () => import('./historique/historique').then(m => m.HistoriqueComponent) },
  { path: 'examens/:id',  loadComponent: () => import('./examens/examen-detail').then(m => m.ExamenDetailComponent) },
];
