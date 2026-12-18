import { Injectable, signal, effect } from '@angular/core';

export type Theme = 'light' | 'dark' | 'system';

@Injectable({
  providedIn: 'root'
})
export class ThemeService {
  private readonly THEME_KEY = 'fracture_ai_theme';
  
  // Signal pour le thème actif
  currentTheme = signal<Theme>('light');
  
  // Signal pour le thème réellement appliqué (résolu si 'system')
  appliedTheme = signal<'light' | 'dark'>('light');

  constructor() {
    // Charger le thème sauvegardé
    this.loadTheme();
    
    // Écouter les changements de préférence système
    this.watchSystemTheme();
    
    // Appliquer le thème quand il change
    effect(() => {
      this.applyTheme(this.appliedTheme());
    });
  }

  /**
   * Charger le thème depuis localStorage
   */
  private loadTheme(): void {
    const saved = localStorage.getItem(this.THEME_KEY) as Theme | null;
    const theme = saved || 'light';
    this.setTheme(theme);
  }

  /**
   * Définir le thème
   */
  setTheme(theme: Theme): void {
    this.currentTheme.set(theme);
    localStorage.setItem(this.THEME_KEY, theme);
    
    // Résoudre le thème si 'system'
    if (theme === 'system') {
      const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
      this.appliedTheme.set(systemPrefersDark ? 'dark' : 'light');
    } else {
      this.appliedTheme.set(theme);
    }
  }

  /**
   * Écouter les changements de thème système
   */
  private watchSystemTheme(): void {
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    
    mediaQuery.addEventListener('change', (e) => {
      if (this.currentTheme() === 'system') {
        this.appliedTheme.set(e.matches ? 'dark' : 'light');
      }
    });
  }

  /**
   * Appliquer le thème au document
   */
  private applyTheme(theme: 'light' | 'dark'): void {
    const root = document.documentElement;
    
    if (theme === 'dark') {
      root.classList.add('dark-theme');
      root.classList.remove('light-theme');
    } else {
      root.classList.add('light-theme');
      root.classList.remove('dark-theme');
    }
    
    // Mettre à jour la meta theme-color pour mobile
    const metaThemeColor = document.querySelector('meta[name="theme-color"]');
    if (metaThemeColor) {
      metaThemeColor.setAttribute('content', theme === 'dark' ? '#1e293b' : '#ffffff');
    }
  }

  /**
   * Toggle entre light et dark (pour un bouton rapide)
   */
  toggleTheme(): void {
    const current = this.appliedTheme();
    this.setTheme(current === 'light' ? 'dark' : 'light');
  }
}
