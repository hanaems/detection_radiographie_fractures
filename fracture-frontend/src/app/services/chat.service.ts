import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { timeout } from 'rxjs/operators';

export interface Conversation {
  id: number;
  user_id: number;
  patient_id?: number;
  examen_id?: number;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
  messages?: Message[];
}

export interface Message {
  id: number;
  role: 'user' | 'assistant' | 'system';
  content: string;
  images?: string[];
  created_at: string;
}

export interface SendMessageRequest {
  content: string;
  images?: string[];
}

export interface SendMessageResponse {
  user_message: Message;
  assistant_message: Message;
}

export interface AnalyzeContextRequest {
  examen_id: number;
  question?: string;
}

export interface AnalyzeContextResponse {
  conversation_id: number;
  analysis: string;
  examen_id: number;
}

@Injectable({
  providedIn: 'root'
})
export class ChatService {
  private apiUrl = 'http://localhost:8000/api/chat';

  constructor(private http: HttpClient) {}

  // ── CONVERSATIONS ────────────────────────────────────────────────────────
  
  createConversation(userId: number, data: { patient_id?: number; examen_id?: number; title?: string }): Observable<Conversation> {
    return this.http.post<Conversation>(`${this.apiUrl}/conversations?user_id=${userId}`, data);
  }

  listConversations(userId: number): Observable<Conversation[]> {
    return this.http.get<Conversation[]>(`${this.apiUrl}/conversations?user_id=${userId}`);
  }

  getConversation(conversationId: number): Observable<Conversation> {
    return this.http.get<Conversation>(`${this.apiUrl}/conversations/${conversationId}`);
  }

  deleteConversation(conversationId: number): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${this.apiUrl}/conversations/${conversationId}`);
  }

  // ── MESSAGES ─────────────────────────────────────────────────────────────
  
  sendMessage(conversationId: number, data: SendMessageRequest): Observable<SendMessageResponse> {
    return this.http.post<SendMessageResponse>(
      `${this.apiUrl}/conversations/${conversationId}/messages`,
      data
    ).pipe(timeout(60000));
  }

  // ── CHAT POST-ANALYSE ────────────────────────────────────────────────────
  
  analyzeWithContext(userId: number, data: AnalyzeContextRequest): Observable<AnalyzeContextResponse> {
    return this.http.post<AnalyzeContextResponse>(
      `${this.apiUrl}/analyze-context?user_id=${userId}`,
      data
    );
  }

  uploadPDF(userId: number, formData: FormData, question?: string): Observable<any> {
    const q = question || 'Résume ce document et donne les informations médicales importantes.';
    return this.http.post(
      `${this.apiUrl}/upload-pdf?user_id=${userId}&question=${encodeURIComponent(q)}`,
      formData
    ).pipe(timeout(60000));
  }
}
