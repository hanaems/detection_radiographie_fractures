import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class AdminService {
  private api = 'http://localhost:8000/api/admin';

  constructor(private http: HttpClient) {}

  private getAdminId(): number {
    return parseInt(localStorage.getItem('userId') || '0');
  }

  getDashboard(): Observable<any> {
    return this.http.get(`${this.api}/dashboard?admin_id=${this.getAdminId()}`);
  }

  getMedecins(): Observable<any[]> {
    return this.http.get<any[]>(`${this.api}/medecins?admin_id=${this.getAdminId()}`);
  }

  getMedecin(id: number): Observable<any> {
    return this.http.get(`${this.api}/medecins/${id}?admin_id=${this.getAdminId()}`);
  }

  toggleMedecin(id: number): Observable<any> {
    return this.http.put(`${this.api}/medecins/${id}/toggle?admin_id=${this.getAdminId()}`, {});
  }

  deleteMedecin(id: number): Observable<any> {
    return this.http.delete(`${this.api}/medecins/${id}?admin_id=${this.getAdminId()}`);
  }

  getStats(): Observable<any> {
    return this.http.get(`${this.api}/stats?admin_id=${this.getAdminId()}`);
  }

  getLogs(): Observable<any[]> {
    return this.http.get<any[]>(`${this.api}/logs?admin_id=${this.getAdminId()}`);
  }

  deleteLog(id: number): Observable<any> {
    return this.http.delete(`${this.api}/logs/${id}?admin_id=${this.getAdminId()}`);
  }

  clearLogs(): Observable<any> {
    return this.http.delete(`${this.api}/logs?admin_id=${this.getAdminId()}`);
  }

  isAdmin(): boolean {
    return localStorage.getItem('userRole') === 'admin';
  }
}
