import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { CustomTranslatePipe } from '../pipes/translate.pipe';
import { SidebarComponent } from '../shared/sidebar/sidebar';
import { TopbarComponent } from '../shared/topbar/topbar';
import { ExamenService, Examen } from '../services/examen.service';

@Component({
  selector: 'app-historique',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, CustomTranslatePipe, SidebarComponent, TopbarComponent],
  templateUrl: './historique.html',
  styleUrls: ['./historique.scss']
})
export class HistoriqueComponent implements OnInit {
  examens: Examen[] = [];
  filtered: Examen[] = [];
  loading = true;
  search = '';
  filterStatut = '';
  
  // Sélection multiple pour suppression en masse
  selectedIds = new Set<number>();
  
  // Pour la modal de modification
  showEditModal = false;
  editingExamen: Examen | null = null;
  editForm = {
    partie_corps: '',
    date_examen: '',
    urgent: false,
    observations: ''
  };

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

  viewExamen(examen: any) {
    // Si l'examen n'est pas encore validé → retourner à la page validation
    if (examen.statut === 'en_validation' || examen.statut === 'analyse_terminee') {
      this.router.navigate(['/analyses'], { queryParams: { examen_id: examen.id } });
    } else {
      this.router.navigate(['/examens', examen.id]);
    }
  }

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

  // ── Modifier un examen ──────────────────────────────────────────────────
  openEditModal(examen: Examen) {
    this.editingExamen = examen;
    this.editForm = {
      partie_corps: examen.partie_corps || '',
      date_examen: examen.date_examen || '',
      urgent: examen.urgent || false,
      observations: ''
    };
    this.showEditModal = true;
    this.cdr.markForCheck();
  }

  closeEditModal() {
    this.showEditModal = false;
    this.editingExamen = null;
    this.cdr.markForCheck();
  }

  saveEdit() {
    if (!this.editingExamen?.id) return;
    
    // Note: Pour l'instant on ne peut modifier que les infos de base
    // La vraie modification nécessiterait un endpoint PUT dans le backend
    alert('Fonctionnalité de modification en cours de développement');
    this.closeEditModal();
  }

  // ── Sélection multiple ──────────────────────────────────────────────────
  toggleSelection(id: number) {
    if (this.selectedIds.has(id)) {
      this.selectedIds.delete(id);
    } else {
      this.selectedIds.add(id);
    }
    this.cdr.markForCheck();
  }

  toggleSelectAll() {
    if (this.selectedIds.size === this.filtered.length) {
      this.selectedIds.clear();
    } else {
      this.filtered.forEach(e => { if (e.id) this.selectedIds.add(e.id); });
    }
    this.cdr.markForCheck();
  }

  isSelected(id: number): boolean {
    return this.selectedIds.has(id);
  }

  get allSelected(): boolean {
    return this.filtered.length > 0 && this.selectedIds.size === this.filtered.length;
  }

  // ── Supprimer un examen ─────────────────────────────────────────────────
  deleteExamen(examen: Examen) {
    if (!examen.id) return;
    if (!confirm(`Supprimer l'examen de ${examen.patient_name} ?`)) return;
    
    this.examenService.deleteExamen(examen.id).subscribe({
      next: () => {
        this.loadExamens();
        this.cdr.markForCheck();
      },
      error: (err) => {
        console.error('Erreur suppression:', err);
        alert('Erreur lors de la suppression');
      }
    });
  }

  // ── Supprimer la sélection ──────────────────────────────────────────────
  deleteSelected() {
    if (this.selectedIds.size === 0) return;
    if (!confirm(`Supprimer ${this.selectedIds.size} examen(s) ?`)) return;

    const ids = Array.from(this.selectedIds);
    let completed = 0;
    
    ids.forEach(id => {
      this.examenService.deleteExamen(id).subscribe({
        next: () => {
          completed++;
          if (completed === ids.length) {
            this.selectedIds.clear();
            this.loadExamens();
          }
        },
        error: () => {
          completed++;
          if (completed === ids.length) {
            this.selectedIds.clear();
            this.loadExamens();
          }
        }
      });
    });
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
