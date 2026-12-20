import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { SidebarComponent } from '../shared/sidebar/sidebar';
import { ThemeService, Theme } from '../services/theme.service';
import { SettingsService } from '../services/settings.service';

@Component({
  selector: 'app-settings',
  standalone: true,
  imports: [CommonModule, FormsModule, SidebarComponent],
  templateUrl: './settings.html',
  styleUrls: ['./settings.scss']
})
export class SettingsComponent implements OnInit {
  activeTab: 'appearance' | 'language' | 'preferences' | 'security' | 'profile' = 'appearance';
  
  // Apparence
  get currentTheme() { return this.themeService.currentTheme(); }
  
  // Langue
  get currentLanguage() { return this.settingsService.settings().language; }
  
  // Préférences
  get settings() { return this.settingsService.settings(); }
  
  // Pour accéder aux propriétés dans le template
  get dateFormat() { return this.settings.dateFormat; }
  get notificationsEnabled() { return this.settings.notificationsEnabled; }
  get notifyNewAnalysis() { return this.settings.notifyNewAnalysis; }
  get notifyAppointments() { return this.settings.notifyAppointments; }
  get compactMode() { return this.settings.compactMode; }
  get showAvatars() { return this.settings.showAvatars; }
  
  // Sécurité
  passwordForm = {
    currentPassword: '',
    newPassword: '',
    confirmPassword: ''
  };
  
  // Profil
  userId = 0;
  userInfo = {
    firstName: '',
    lastName: '',
    email: '',
    phone: '',
    specialty: '',
    avatar: ''
  };
  
  saving = false;
  message = '';
  messageType: 'success' | 'error' = 'success';

  constructor(
    public themeService: ThemeService,
    public settingsService: SettingsService
  ) {}

  ngOnInit() {
    this.userId = parseInt(localStorage.getItem('userId') || '0');
    this.loadUserProfile();
  }

  // ── APPARENCE ────────────────────────────────────────────────────────────
  
  setTheme(theme: Theme) {
    this.themeService.setTheme(theme);
    this.settingsService.updateSetting('theme', theme);
    this.showMessage('Thème appliqué avec succès', 'success');
  }

  // ── LANGUE ───────────────────────────────────────────────────────────────
  
  setLanguage(lang: 'fr' | 'en') {
    this.settingsService.updateSetting('language', lang);
    this.showMessage(
      lang === 'fr' ? 'Langue mise à jour avec succès' : 'Language updated successfully',
      'success'
    );
    // TODO: Implémenter le changement de langue réel avec i18n
  }

  // ── PRÉFÉRENCES ──────────────────────────────────────────────────────────
  
  updatePreference(key: keyof typeof this.settings, value: any) {
    this.settingsService.updateSetting(key as any, value);
    this.showMessage('Préférence mise à jour', 'success');
  }

  // ── SÉCURITÉ ─────────────────────────────────────────────────────────────
  
  async changePassword() {
    if (this.passwordForm.newPassword !== this.passwordForm.confirmPassword) {
      this.showMessage('Les mots de passe ne correspondent pas', 'error');
      return;
    }
    
    if (this.passwordForm.newPassword.length < 8) {
      this.showMessage('Le mot de passe doit contenir au moins 8 caractères', 'error');
      return;
    }
    
    this.saving = true;
    
    // TODO: Appeler l'API pour changer le mot de passe
    setTimeout(() => {
      this.saving = false;
      this.showMessage('Mot de passe modifié avec succès', 'success');
      this.passwordForm = {
        currentPassword: '',
        newPassword: '',
        confirmPassword: ''
      };
    }, 1000);
  }

  // ── PROFIL ───────────────────────────────────────────────────────────────
  
  loadUserProfile() {
    // TODO: Charger depuis l'API
    const firstName = localStorage.getItem('firstName') || '';
    const lastName = localStorage.getItem('lastName') || '';
    const email = localStorage.getItem('email') || '';
    
    this.userInfo = {
      firstName,
      lastName,
      email,
      phone: '',
      specialty: '',
      avatar: ''
    };
  }

  async saveProfile() {
    this.saving = true;
    
    // TODO: Sauvegarder via l'API
    setTimeout(() => {
      this.saving = false;
      this.showMessage('Profil mis à jour avec succès', 'success');
      
      // Mettre à jour localStorage
      localStorage.setItem('firstName', this.userInfo.firstName);
      localStorage.setItem('lastName', this.userInfo.lastName);
      localStorage.setItem('email', this.userInfo.email);
    }, 1000);
  }

  onAvatarChange(event: Event) {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files[0]) {
      const reader = new FileReader();
      reader.onload = (e: any) => {
        this.userInfo.avatar = e.target.result;
      };
      reader.readAsDataURL(input.files[0]);
    }
  }

  // ── HELPERS ──────────────────────────────────────────────────────────────
  
  private showMessage(message: string, type: 'success' | 'error') {
    this.message = message;
    this.messageType = type;
    setTimeout(() => {
      this.message = '';
    }, 3000);
  }
}
