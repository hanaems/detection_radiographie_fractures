import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { SidebarComponent } from '../shared/sidebar/sidebar';
import { ExamenService, Examen } from '../services/examen.service';

@Component({
  selector: 'app-examen-detail',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, SidebarComponent],
  templateUrl: './examen-detail.html',
  styleUrls: ['./examen-detail.scss']
})
export class ExamenDetailComponent implements OnInit {
  examen: Examen | null = null;
  loading = true;
  showDeleteConfirm = false;
  deleting = false;

  statusLabels: Record<string, string> = {
    en_attente: 'En attente', en_analyse: 'En analyse',
    analyse_terminee: 'Analysé', en_validation: 'À valider',
    valide: 'Validé', rejete: 'Rejeté',
  };

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private examenService: ExamenService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    this.loadExamen(id);
  }

  loadExamen(id: number) {
    this.loading = true;
    this.examenService.getExamen(id).subscribe({
      next: (data) => { this.examen = data; this.loading = false; this.cdr.markForCheck(); },
      error: () => { this.loading = false; this.router.navigate(['/historique']); }
    });
  }

  goBack() { this.router.navigate(['/historique']); }

  downloadPDF() {
    if (!this.examen?.id) return;
    this.examenService.downloadRapport(this.examen.id).subscribe({
      next: (blob) => {
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `rapport_examen_${this.examen!.id}.pdf`;
        a.click();
        URL.revokeObjectURL(url);
      }
    });
  }

  confirmDelete() { this.showDeleteConfirm = true; this.cdr.markForCheck(); }
  cancelDelete()  { this.showDeleteConfirm = false; this.cdr.markForCheck(); }

  deleteExamen() {
    if (!this.examen?.id) return;
    this.deleting = true;
    this.examenService.deleteExamen(this.examen.id).subscribe({
      next: () => this.router.navigate(['/historique']),
      error: () => { this.deleting = false; this.cdr.markForCheck(); }
    });
  }

  formatDate(d: string | undefined): string {
    if (!d) return '—';
    return new Date(d).toLocaleDateString('fr-FR');
  }

  badgeClass(s: string | undefined): string {
    const m: Record<string, string> = {
      en_attente:'badge-gray', en_analyse:'badge-blue', analyse_terminee:'badge-blue',
      en_validation:'badge-orange', valide:'badge-green', rejete:'badge-red'
    };
    return 'badge ' + (m[s||''] || 'badge-gray');
  }
}
