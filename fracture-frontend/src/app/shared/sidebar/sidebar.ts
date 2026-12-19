import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { ThemeService } from '../../services/theme.service';

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [CommonModule, RouterModule],
  templateUrl: './sidebar.html',
  styleUrls: ['./sidebar.scss']
})
export class SidebarComponent implements OnInit {
  patientCount = 0;
  isDark = false;

  constructor(private themeService: ThemeService, private cdr: ChangeDetectorRef) {}

  ngOnInit() {
    this.watchTheme();
  }

  private watchTheme() {
    // Écouter les changements de classe sur documentElement
    const observer = new MutationObserver(() => { this.checkTheme(); });
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    this.checkTheme(); // vérification initiale
  }

  private checkTheme() {
    const dark = document.documentElement.classList.contains('dark-theme');
    if (dark !== this.isDark) {
      this.isDark = dark;
      this.cdr.detectChanges();
    }
  }
}
