import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface Examen {
  id?: number;
  patient_id: number;
  patient_name?: string;
  partie_corps?: string;
  date_examen?: string;
  urgent?: boolean;
  statut?: string;
  image_originale?: string;
  image_annotee?: string;
  image_gradcam?: string;
  ai_result?: AIResult;
  validation?: Validation;
  has_ai_result?: boolean;
  has_validation?: boolean;
  created_at?: string;
}

export interface AIResult {
  eff_prediction: string;
  eff_confidence: number;
  eff_prob_fracture: number;
  eff_prob_normal: number;
  yolo_nb_detections: number;
  yolo_has_fracture: boolean;
  yolo_detections: { label: string; conf: number; color: string }[];
  accord: boolean;
}

export interface Validation {
  decision: string;
  fracture_finale: boolean;
  type_fracture?: string;
  localisation?: string;
  observations?: string;
  validated_at?: string;
  include_recommendations?: boolean;
}

@Injectable({ providedIn: 'root' })
export class ExamenService {
  private api = 'http://localhost:8000/api';

  constructor(private http: HttpClient) {}

  private getDoctorId(): number {
    return parseInt(localStorage.getItem('userId') || '0');
  }

  createExamen(data: { patient_id: number; partie_corps?: string; date_examen?: string; urgent?: boolean }): Observable<Examen> {
    return this.http.post<Examen>(`${this.api}/examens`, data);
  }

  analyzeExamen(examenId: number, file: File): Observable<any> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post(`${this.api}/examens/${examenId}/analyze`, formData);
  }

  validateExamen(examenId: number, data: {
    decision: string;
    fracture_finale?: boolean;
    type_fracture?: string;
    localisation?: string;
    observations?: string;
    include_recommendations?: boolean;
  }): Observable<any> {
    return this.http.post(`${this.api}/examens/${examenId}/validate`, data);
  }

  getExamen(id: number): Observable<Examen> {
    return this.http.get<Examen>(`${this.api}/examens/${id}`);
  }

  getExamens(): Observable<Examen[]> {
    return this.http.get<Examen[]>(`${this.api}/examens?doctor_id=${this.getDoctorId()}`);
  }

  getRapportUrl(examenId: number): string {
    return `${this.api}/examens/${examenId}/rapport`;
  }

  downloadRapport(examenId: number): Observable<Blob> {
    return this.http.get(`${this.api}/examens/${examenId}/rapport`, { 
      responseType: 'blob',
      withCredentials: false
    });
  }

  downloadCertificat(examenId: number, nbJours: number): Observable<Blob> {
    return this.http.get(`${this.api}/examens/${examenId}/certificat?nb_jours=${nbJours}`, { 
      responseType: 'blob',
      withCredentials: false
    });
  }

  deleteExamen(id: number): Observable<any> {
    return this.http.delete(`${this.api}/examens/${id}`);
  }

  correctPrediction(examenId: number, correction: 'fractured' | 'normal'): Observable<any> {
    return this.http.post(`${this.api}/examens/${examenId}/correct-prediction?correction=${correction}`, {});
  }

  getCorrectionStats(): Observable<any> {
    return this.http.get(`${this.api}/corrections/stats`);
  }
}
