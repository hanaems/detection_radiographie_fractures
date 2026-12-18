import { Component, OnInit, HostListener } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { ThemeService } from '../../services/theme.service';
import { I18nService } from '../../services/i18n.service';
import { CustomTranslatePipe } from '../../pipes/translate.pipe';
import { AuthService } from '../../services/auth.service';
import { UserProfileService } from '../../services/user-profile.service';
import { debounceTime, Subject } from 'rxjs';

interface SearchResult {
  type: 'patient' | 'examen';
  id: number;
  title: string;
  subtitle: string;
  status?: string;
  statusLabel?: string;
  route: string[];
}

@Component({
  selector: 'app-topbar',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule, CustomTranslatePipe],
  templateUrl: './topbar.html',
  styleUrls: ['./topbar.scss']
})
export class TopbarComponent implements OnInit {
  currentTheme: 'light' | 'dark' | 'system' = 'light';
  currentLang: string = 'fr';
  
  showUserMenu = false;
  userName = '';
  userRole = '';
  userPhoto: string | null = null;

  // Recherche
  searchQuery = '';
  showSearchResults = false;
  searchResults: SearchResult[] = [];
  isSearching = false;
  private searchSubject = new Subject<string>();

  private api = 'http://localhost:8000/api';

  constructor(
    private themeService: ThemeService,
    private i18n: I18nService,
    private authService: AuthService,
    private userProfileService: UserProfileService,
    private http: HttpClient,
    private router: Router
  ) {}

  ngOnInit() {
    this.currentTheme = this.themeService.currentTheme();
    
    // Initialiser la langue depuis notre service
    this.currentLang = this.i18n.getCurrentLang();
    
    this.loadUserInfo();
    this.setupSearch();
    
    // Écouter les mises à jour de profil
    this.userProfileService.profile$.subscribe(profile => {
      if (profile) {
        this.userName = `Dr. ${profile.firstName} ${profile.lastName}`.trim();
        this.userRole = profile.speciality || 'Médecin';
        this.userPhoto = profile.photo;
      }
    });
  }

  async loadUserInfo() {
    const userId = localStorage.getItem('userId');
    
    if (userId) {
      try {
        // Récupérer les vraies infos du médecin depuis l'API
        const user: any = await this.http.get(`${this.api}/users/${userId}`).toPromise();
        
        const firstName = user.first_name || '';
        const lastName = user.last_name || '';
        const speciality = user.speciality || 'Médecin';
        const photo = user.photo || null;
        
        this.userName = `Dr. ${firstName} ${lastName}`.trim() || 'Dr. Utilisateur';
        this.userRole = speciality;
        this.userPhoto = photo;
        
        // Mettre à jour le service partagé
        this.userProfileService.updateProfile({
          firstName,
          lastName,
          speciality,
          photo
        });
      } catch (error) {
        console.error('Erreur chargement user:', error);
        // Fallback sur localStorage
        const firstName = localStorage.getItem('userFirstName') || '';
        const lastName = localStorage.getItem('userLastName') || '';
        this.userName = `Dr. ${firstName} ${lastName}`.trim() || 'Dr. Utilisateur';
        this.userRole = localStorage.getItem('userSpeciality') || 'Médecin';
        this.userPhoto = localStorage.getItem('userPhoto');
      }
    }
  }

  setupSearch() {
    this.searchSubject
      .pipe(debounceTime(300))
      .subscribe(query => {
        if (query.trim().length > 0) {
          this.performSearch(query);
        } else {
          this.searchResults = [];
          this.isSearching = false;
        }
      });
  }

  onSearch() {
    this.isSearching = true;
    this.searchSubject.next(this.searchQuery);
  }

  async performSearch(query: string) {
    const doctorId = localStorage.getItem('userId');
    this.searchResults = [];
    
    try {
      // Rechercher dans les patients
      const patients: any = await this.http.get(`${this.api}/patients?doctor_id=${doctorId}`).toPromise();
      const patientResults = patients
        .filter((p: any) => 
          p.first_name?.toLowerCase().includes(query.toLowerCase()) ||
          p.last_name?.toLowerCase().includes(query.toLowerCase())
        )
        .slice(0, 5)
        .map((p: any) => ({
          type: 'patient' as const,
          id: p.id,
          title: `${p.first_name} ${p.last_name}`,
          subtitle: this.i18n.instant(p.sexe === 'M' ? 'TOPBAR.PATIENT_MALE' : 'TOPBAR.PATIENT_FEMALE'),
          route: ['/patients', p.id.toString()]
        }));

      // Rechercher dans les examens
      const examens: any = await this.http.get(`${this.api}/examens?doctor_id=${doctorId}`).toPromise();
      const examenResults = examens
        .filter((e: any) => 
          e.partie_corps?.toLowerCase().includes(query.toLowerCase()) ||
          e.patient?.first_name?.toLowerCase().includes(query.toLowerCase()) ||
          e.patient?.last_name?.toLowerCase().includes(query.toLowerCase())
        )
        .slice(0, 5)
        .map((e: any) => ({
          type: 'examen' as const,
          id: e.id,
          title: `${this.i18n.instant('TOPBAR.EXAM_RADIO')} ${e.partie_corps || ''}`.trim(),
          subtitle: e.patient ? `${e.patient.first_name} ${e.patient.last_name}` : this.i18n.instant('TOPBAR.PATIENT_UNKNOWN'),
          status: e.statut,
          statusLabel: this.getStatusLabel(e.statut),
          route: ['/analyses'],
          queryParams: { examen_id: e.id }
        }));

      this.searchResults = [...patientResults, ...examenResults];
    } catch (error) {
      console.error('Erreur recherche:', error);
    } finally {
      this.isSearching = false;
    }
  }

  getStatusLabel(status: string): string {
    const statusKey = status.toUpperCase().replace(/-/g, '_');
    return this.i18n.instant(`TOPBAR.STATUS.${statusKey}`);
  }

  navigateToResult(result: SearchResult) {
    this.showSearchResults = false;
    this.searchQuery = '';
    
    if (result.type === 'examen' && (result as any).queryParams) {
      this.router.navigate(result.route, { queryParams: (result as any).queryParams });
    } else {
      this.router.navigate(result.route);
    }
  }

  clearSearch() {
    this.searchQuery = '';
    this.searchResults = [];
    this.showSearchResults = false;
  }

  toggleTheme() {
    const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
    this.themeService.setTheme(newTheme);
    this.currentTheme = newTheme;
  }

  toggleLanguage() {
    const newLang = this.currentLang === 'fr' ? 'en' : 'fr';
    this.i18n.setLang(newLang);
    this.currentLang = newLang;
  }

  toggleUserMenu() {
    this.showUserMenu = !this.showUserMenu;
  }

  closeUserMenu() {
    this.showUserMenu = false;
  }

  logout() {
    this.authService.logout();
    this.showUserMenu = false;
  }

  @HostListener('document:click', ['$event'])
  onDocumentClick(event: MouseEvent) {
    const target = event.target as HTMLElement;
    if (!target.closest('.user-menu')) {
      this.showUserMenu = false;
    }
    if (!target.closest('.search-container')) {
      this.showSearchResults = false;
    }
  }
}
