import { Injectable, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { TranslateService } from '@ngx-translate/core';

export interface UserSettings {
  // Apparence
  theme: 'light' | 'dark' | 'system';
  
  // Langue
  language: 'fr' | 'en';
  
  // Préférences
  dateFormat: 'DD/MM/YYYY' | 'MM/DD/YYYY' | 'YYYY-MM-DD';
  notificationsEnabled: boolean;
  notifyNewAnalysis: boolean;
  notifyAppointments: boolean;
  
  // Affichage
  compactMode: boolean;
  showAvatars: boolean;
}

const DEFAULT_SETTINGS: UserSettings = {
  theme: 'light',
  language: 'fr',
  dateFormat: 'DD/MM/YYYY',
  notificationsEnabled: true,
  notifyNewAnalysis: true,
  notifyAppointments: true,
  compactMode: false,
  showAvatars: true
};

@Injectable({
  providedIn: 'root'
})
export class SettingsService {
  private readonly SETTINGS_KEY = 'fracture_ai_settings';
  private apiUrl = 'http://localhost:8000/api';

  // Signal pour les paramètres
  settings = signal<UserSettings>(DEFAULT_SETTINGS);

  constructor(
    private http: HttpClient,
    private translate: TranslateService
  ) {
    this.loadSettings();
  }

  /**
   * Charger les paramètres depuis localStorage
   */
  private loadSettings(): void {
    const saved = localStorage.getItem(this.SETTINGS_KEY);
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        this.settings.set({ ...DEFAULT_SETTINGS, ...parsed });
      } catch (e) {
        console.error('Error loading settings:', e);
      }
    }
  }

  /**
   * Sauvegarder les paramètres
   */
  private saveSettings(settings: UserSettings): void {
    localStorage.setItem(this.SETTINGS_KEY, JSON.stringify(settings));
    this.settings.set(settings);
  }

  /**
   * Mettre à jour un paramètre
   */
  updateSetting<K extends keyof UserSettings>(key: K, value: UserSettings[K]): void {
    const updated = { ...this.settings(), [key]: value };
    this.saveSettings(updated);
    
    // Si c'est la langue, appliquer le changement
    if (key === 'language') {
      this.translate.use(value as string);
    }
  }

  /**
   * Mettre à jour plusieurs paramètres
   */
  updateSettings(partial: Partial<UserSettings>): void {
    const updated = { ...this.settings(), ...partial };
    this.saveSettings(updated);
    
    // Si la langue est modifiée, l'appliquer
    if (partial.language) {
      this.translate.use(partial.language);
    }
  }

  /**
   * Réinitialiser aux paramètres par défaut
   */
  resetSettings(): void {
    this.saveSettings(DEFAULT_SETTINGS);
    this.translate.use(DEFAULT_SETTINGS.language);
  }

  /**
   * Synchroniser avec le backend (optionnel)
   */
  syncWithBackend(userId: number): Observable<UserSettings> {
    return this.http.get<UserSettings>(`${this.apiUrl}/users/${userId}/settings`).pipe(
      tap(settings => this.saveSettings(settings))
    );
  }

  /**
   * Sauvegarder sur le backend (optionnel)
   */
  saveToBackend(userId: number): Observable<any> {
    return this.http.put(`${this.apiUrl}/users/${userId}/settings`, this.settings());
  }
}
