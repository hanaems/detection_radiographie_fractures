import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Patient {
  id?: number;
  doctor_id?: number;
  first_name: string;
  last_name: string;
  full_name?: string;
  date_naissance?: string;
  sexe?: string;
  telephone?: string;
  adresse?: string;
  antecedents?: string;
  created_at?: string;
  nb_examens?: number;
  examens?: any[];
}

@Injectable({ providedIn: 'root' })
export class PatientService {
  private api = 'http://localhost:8000/api';

  constructor(private http: HttpClient) {}

  private getDoctorId(): number {
    return parseInt(localStorage.getItem('userId') || '0');
  }

  getPatients(): Observable<Patient[]> {
    return this.http.get<Patient[]>(`${this.api}/patients?doctor_id=${this.getDoctorId()}`);
  }

  getPatient(id: number): Observable<Patient> {
    return this.http.get<Patient>(`${this.api}/patients/${id}`);
  }

  createPatient(data: Patient): Observable<Patient> {
    return this.http.post<Patient>(`${this.api}/patients?doctor_id=${this.getDoctorId()}`, data);
  }

  updatePatient(id: number, data: Patient): Observable<Patient> {
    return this.http.put<Patient>(`${this.api}/patients/${id}`, data);
  }

  deletePatient(id: number): Observable<any> {
    return this.http.delete(`${this.api}/patients/${id}`);
  }
}
