import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { SidebarComponent } from '../shared/sidebar/sidebar';
import { ExamenService, Examen } from '../services/examen.service';

@Component({
  selector: 'app-historique',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, SidebarComponent],
  templateUrl: './historique.html',
  styleUrls: ['./historique.scss']
})
export class HistoriqueComponent implements OnInit {
  examens: Examen[] = [];
  filtered: Examen[] = [];
  loading = true;
  search = '';
  filterStatut = '';

  statusLabels: Record<string, string> = {
    en_attente:       'En attente',
    en_analyse:       'En analyse',
    analyse_terminee: 'Analysé',
    en_validation:    'À valider',
    valide:           'Validé',
    rejete:           'Rejeté',
  };

  constructor(private examenService: ExamenService, private cdr: ChangeDetectorRef, private router: Router) {}

  ngOnInit() { this.loadExamens(); }

  viewExamen(id: number) { this.router.navigate(['/examens', id]); }

  loadExamens() {
    this.loading = true;
    this.examenService.getExamens().subscribe({
      next: (data) => {
        this.examens  = data || [];
        this.filtered = data || [];
        this.loading  = false;
        this.cdr.markForCheck();
      },
      error: () => { this.loading = false; this.cdr.markForCheck(); }
    });
  }

  applyFilters() {
    const q = this.search.toLowerCase();
    this.filtered = this.examens.filter(e => {
      const matchSearch = !q ||
        (e.patient_name || '').toLowerCase().includes(q) ||
        (e.partie_corps  || '').toLowerCase().includes(q);
      const matchStatut = !this.filterStatut || e.statut === this.filterStatut;
      return matchSearch && matchStatut;
    });
    this.cdr.markForCheck();
  }

  downloadPDF(e: Examen) {
    if (!e.id) return;
    this.examenService.downloadRapport(e.id).subscribe({
      next: (blob) => {
        const url = URL.createObjectURL(blob);
        const a   = document.createElement('a');
        a.href    = url;
        a.download = `rapport_examen_${e.id}_${e.patient_name}.pdf`;
        a.click();
        URL.revokeObjectURL(url);
      }
    });
  }

  formatDate(d: string | undefined): string {
    if (!d) return '—';
    return new Date(d).toLocaleDateString('fr-FR');
  }

  badgeClass(statut: string | undefined): string {
    const map: Record<string, string> = {
      en_attente: 'badge-gray', en_analyse: 'badge-blue',
      analyse_terminee: 'badge-blue', en_validation: 'badge-orange',
      valide: 'badge-green', rejete: 'badge-red',
    };
    return 'badge ' + (map[statut || ''] || 'badge-gray');
  }
}
