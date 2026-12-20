import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { CommonModule } from '@angular/common';
import { CustomTranslatePipe } from '../pipes/translate.pipe';
import { AuthService } from '../services/auth.service';
import { UserProfileService } from '../services/user-profile.service';
import { SidebarComponent } from '../shared/sidebar/sidebar';
import { TopbarComponent } from '../shared/topbar/topbar';

@Component({
  selector: 'app-profile',
  standalone: true,
  imports: [CommonModule, FormsModule, CustomTranslatePipe, SidebarComponent, TopbarComponent],
  templateUrl: './profile.html',
  styleUrls: ['./profile.scss']
})
export class ProfileComponent implements OnInit {
  profile = {
    fullName: '',
    email: '',
    phone: '',
    speciality: '',
    address: '',
    rpps: '',
    photo: null as string | null
  };

  photoPreview: string | null = null;
  currentPassword = '';
  newPassword = '';
  confirmPassword = '';
  editMode = false;
  showCurrentPassword = false;
  userId: number | null = null;

  constructor(
    private router: Router,
    private authService: AuthService,
    private userProfileService: UserProfileService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    // Récupérer l'ID utilisateur
    const userIdStr = localStorage.getItem('userId');
    if (!userIdStr) {
      alert('Session expirée, veuillez vous reconnecter');
      this.router.navigate(['/auth/login']);
      return;
    }
    
    this.userId = parseInt(userIdStr);
    this.loadProfile();
  }

  loadProfile() {
    if (!this.userId) return;

    this.authService.getProfile(this.userId).subscribe({
      next: (data) => {
        this.profile = {
          fullName: data.full_name || '',
          email: data.email || '',
          phone: data.phone || '',
          speciality: data.speciality || '',
          address: data.address || '',
          rpps: data.rpps || '',
          photo: data.photo
        };
        this.photoPreview = data.photo;
      },
      error: (err) => {
        console.error('Erreur chargement profil:', err);
        alert('Erreur de chargement du profil');
      }
    });
  }

  onPhotoChange(event: any) {
    const file = event.target.files[0];
    
    console.log('📸 onPhotoChange appelé', {
      file: file ? file.name : 'null',
      size: file ? file.size : 0,
      type: file ? file.type : 'unknown'
    });
    
    if (file) {
      // Vérifier la taille du fichier (max 5MB)
      if (file.size > 5 * 1024 * 1024) {
        alert('La photo est trop grande. Taille maximum : 5MB');
        return;
      }

      // Vérifier le type de fichier
      if (!file.type.startsWith('image/')) {
        alert('Veuillez sélectionner une image valide');
        return;
      }

      console.log('✅ Validation OK, lecture du fichier...');
      
      const reader = new FileReader();
      reader.onload = (e: any) => {
        const base64 = e.target.result;
        
        console.log('✅ Fichier lu avec succès!', {
          base64Length: base64.length,
          preview: base64.substring(0, 50) + '...'
        });
        
        this.photoPreview = base64;
        this.profile.photo = base64;
        
        console.log('✅ photoPreview et profile.photo mis à jour');
        console.log('photoPreview:', this.photoPreview ? this.photoPreview.substring(0, 50) + '...' : 'null');
        
        // Activer automatiquement le mode édition si pas déjà actif
        if (!this.editMode) {
          this.editMode = true;
          console.log('✅ Mode édition activé');
        }
        
        // FORCER la détection des changements Angular
        this.cdr.detectChanges();
        console.log('✅ Détection des changements forcée');
      };
      
      reader.onerror = (error) => {
        console.error('❌ Erreur lecture fichier:', error);
        alert('Erreur lors de la lecture du fichier');
      };
      
      reader.readAsDataURL(file);
    } else {
      console.log('❌ Aucun fichier sélectionné');
    }
  }

  saveProfile() {
    if (!this.userId) return;

    // Préparer les données à envoyer (seulement les champs modifiés)
    const profileData: any = {};
    
    if (this.profile.fullName) profileData.full_name = this.profile.fullName;
    if (this.profile.phone) profileData.phone = this.profile.phone;
    if (this.profile.speciality) profileData.speciality = this.profile.speciality;
    if (this.profile.address) profileData.address = this.profile.address;
    if (this.profile.rpps) profileData.rpps = this.profile.rpps;
    if (this.profile.photo) profileData.photo = this.profile.photo;

    console.log('Envoi des données:', {
      ...profileData,
      photo: profileData.photo ? `base64 (${profileData.photo.length} chars)` : null
    });

    // Sauvegarder le profil
    this.authService.updateProfile(this.userId, profileData).subscribe({
      next: (response) => {
        console.log('Réponse backend:', response);
        
        // Mettre à jour le service partagé pour notifier la topbar
        const nameParts = this.profile.fullName.split(' ');
        const firstName = nameParts[0] || '';
        const lastName = nameParts.slice(1).join(' ') || '';
        
        this.userProfileService.updateProfile({
          firstName,
          lastName,
          speciality: this.profile.speciality,
          photo: this.profile.photo
        });
        
        // Gérer le changement de mot de passe si nécessaire
        if (this.newPassword) {
          if (!this.currentPassword) {
            alert('Veuillez saisir votre mot de passe actuel');
            return;
          }
          if (this.newPassword !== this.confirmPassword) {
            alert('Les nouveaux mots de passe ne correspondent pas');
            return;
          }
          if (this.newPassword.length < 6) {
            alert('Le mot de passe doit contenir au moins 6 caractères');
            return;
          }

          this.authService.changePassword(this.userId!, this.currentPassword, this.newPassword).subscribe({
            next: () => {
              alert('Profil et mot de passe mis à jour avec succès !');
              this.editMode = false;
              this.currentPassword = '';
              this.newPassword = '';
              this.confirmPassword = '';
              this.loadProfile();
            },
            error: (err) => {
              console.error('Erreur changement mot de passe:', err);
              alert(err.error?.detail || 'Erreur lors du changement de mot de passe');
            }
          });
        } else {
          alert('Profil mis à jour avec succès !');
          this.editMode = false;
          // NE PAS recharger le profil ici, car on vient de le sauvegarder !
          // this.loadProfile();
        }
      },
      error: (err) => {
        console.error('Erreur mise à jour profil:', err);
        alert('Erreur lors de la mise à jour du profil: ' + (err.error?.detail || err.message));
      }
    });
  }

  cancel() {
    this.loadProfile();
    this.editMode = false;
    this.currentPassword = '';
    this.newPassword = '';
    this.confirmPassword = '';
  }
}
