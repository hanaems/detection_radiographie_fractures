import { Component, signal, OnInit } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { TranslateService } from '@ngx-translate/core';
import { ThemeService } from './services/theme.service';
import { SettingsService } from './services/settings.service';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet],
  templateUrl: './app.html',
  styleUrl: './app.scss'
})
export class App implements OnInit {
  protected readonly title = signal('fracture-frontend');

  constructor(
    private translate: TranslateService,
    private themeService: ThemeService,
    private settingsService: SettingsService
  ) {
    // La langue est déjà configurée dans app.config.ts
    console.log('🌐 TranslateService disponible:', !!this.translate);
  }

  ngOnInit() {
    // Charger la langue sauvegardée
    const savedLang = this.settingsService.settings().language;
    console.log('🌐 Langue sauvegardée:', savedLang);
    this.translate.use(savedLang).subscribe({
      next: () => console.log('✅ Langue chargée:', savedLang),
      error: (err) => console.error('❌ Erreur chargement langue:', err)
    });
    
    // Le thème sera appliqué automatiquement via ThemeService
  }
}
