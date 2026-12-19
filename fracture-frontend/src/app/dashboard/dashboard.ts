import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { SidebarComponent } from '../shared/sidebar/sidebar';
import { TopbarComponent } from '../shared/topbar/topbar';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule, SidebarComponent, TopbarComponent],
  templateUrl: './dashboard.html',
  styleUrls: ['./dashboard.scss']
})
export class DashboardComponent implements OnInit {
  stats: any = {
    patientsInscrits: 0, fracturesTraitees: 0, rendezVous: 0, suivis: 0,
    totalExamens: 0, enAttente: 0, valides: 0, anomaliesDetectees: 0,
    confirmes: 0, corriges: 0, rejetes: 0, femmes: 0, hommes: 0
  };
  recentPatients: any[] = [];
  upcomingAppointments: any[] = [];
  searchQuery = '';
  doctorName = '';
  today = '';
  loading = true;

  lineFilter: 'month' | 'week' | 'year' = 'month';
  lineData1: number[] = [];
  lineData2: number[] = [];
  lineLabels: string[] = [];

  get linePoints1() { return this.getPoints(this.lineData1); }
  get linePoints2() { return this.getPoints(this.lineData2); }

  get donutTotal(): number {
    return (this.stats.patientsInscrits||0) + (this.stats.totalExamens||0) +
           (this.stats.anomaliesDetectees||0) + (this.stats.valides||0) + (this.stats.enAttente||0);
  }

  getPct(val: number): number {
    const t = this.donutTotal || 1;
    return Math.round((val / t) * 100);
  }

  getDonutDash(val: number): number {
    const circumference = 2 * Math.PI * 70;
    return (val / (this.donutTotal || 1)) * circumference;
  }

  getDonutOffset(prev: number): number {
    const circumference = 2 * Math.PI * 70;
    return -((prev / (this.donutTotal || 1)) * circumference);
  }

  setFilter(f: 'week' | 'month' | 'year') {
    this.lineFilter = f;
    this.buildLineData();
  }

  buildLineData() {
    const t = this.stats.totalExamens || 0;
    const a = this.stats.anomaliesDetectees || 0;
    if (this.lineFilter === 'week') {
      this.lineLabels = ['Lun','Mar','Mer','Jeu','Ven','Sam','Dim'];
      this.lineData1  = [0, 0, 0, t>0?1:0, t>1?1:0, t>2?1:0, t];
      this.lineData2  = [0, 0, 0, a>0?1:0, a>1?1:0, a>2?1:0, a];
    } else if (this.lineFilter === 'year') {
      this.lineLabels = ['Jan','Fév','Mar','Avr','Mai','Jun','Jul','Aoû','Sep','Oct','Nov','Déc'];
      this.lineData1  = [0,0,0,0,0,0,0,0,0,0,0,t];
      this.lineData2  = [0,0,0,0,0,0,0,0,0,0,0,a];
    } else {
      this.lineLabels = ['1','5','10','15','20','25','31'];
      this.lineData1  = [0, Math.floor(t*0.2), Math.floor(t*0.4), Math.floor(t*0.5), Math.floor(t*0.7), Math.floor(t*0.9), t];
      this.lineData2  = [0, Math.floor(a*0.2), Math.floor(a*0.4), Math.floor(a*0.5), Math.floor(a*0.7), Math.floor(a*0.9), a];
    }
  }

  getPoints(data: number[]): {x:number,y:number}[] {
    if (!data.length) return [];
    const max = Math.max(...data, 1);
    const W = 400, H = 140, pad = 10;
    return data.map((v,i) => ({
      x: (i / (data.length-1)) * (W - 2*pad) + pad,
      y: H - pad - (v/max) * (H - 2*pad)
    }));
  }

  linePath(data: number[]): string {
    const pts = this.getPoints(data);
    if (!pts.length) return '';
    let d = `M ${pts[0].x} ${pts[0].y}`;
    for (let i=1; i<pts.length; i++) {
      const cp = (pts[i].x - pts[i-1].x) * 0.4;
      d += ` C ${pts[i-1].x+cp} ${pts[i-1].y} ${pts[i].x-cp} ${pts[i].y} ${pts[i].x} ${pts[i].y}`;
    }
    return d;
  }

  linePathFill(data: number[]): string {
    const pts = this.getPoints(data);
    if (!pts.length) return '';
    const W = 400, H = 160;
    return this.linePath(data) + ` L ${pts[pts.length-1].x} ${H} L ${pts[0].x} ${H} Z`;
  }

  constructor(private http: HttpClient, private cdr: ChangeDetectorRef) {}

  ngOnInit() {
    this.doctorName = this.getFirstName();
    this.today      = this.formatToday();
    this.loadData();
  }

  getFirstName(): string {
    const full = localStorage.getItem('userName') || '';
    return full.split(' ')[0] || 'Docteur';
  }

  formatToday(): string {
    return new Date().toLocaleDateString('fr-FR', {
      weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
    });
  }

  loadData() {
    this.http.get<any>('http://localhost:8000/api/dashboard/stats').subscribe({
      next: (data) => {
        this.stats               = { ...this.stats, ...(data.stats || {}) };
        this.recentPatients      = data.recentPatients      || [];
        this.upcomingAppointments= data.upcomingAppointments|| [];
        this.buildLineData();
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: () => { this.loading = false; this.cdr.detectChanges(); }
    });
  }

  getInitials(name: string): string {
    return name.split(' ').map(n => n[0]).join('').substring(0,2).toUpperCase();
  }

  getAvatarColor(name: string): string {
    const colors = ['#2563eb','#7c3aed','#059669','#d97706','#dc2626','#0891b2'];
    let hash = 0;
    for (const c of name) hash = c.charCodeAt(0) + ((hash << 5) - hash);
    return colors[Math.abs(hash) % colors.length];
  }

  getStatusClass(statut: string): string {
    const map: Record<string,string> = {
      'valide':'status-done', 'en_validation':'status-pending',
      'en_attente':'status-wait', 'rejete':'status-rejected',
      'En traitement':'status-done', 'Consultation':'status-pending'
    };
    return map[statut] || 'status-wait';
  }

  getStatusLabel(statut: string): string {
    const map: Record<string,string> = {
      'valide':'Validé','en_validation':'À valider',
      'en_attente':'En attente','rejete':'Rejeté',
      'En traitement':'En traitement','Consultation':'Consultation'
    };
    return map[statut] || statut;
  }

  get totalValidations(): number {
    return (this.stats.confirmes||0) + (this.stats.corriges||0) + (this.stats.rejetes||0);
  }

  get tauxValidation(): number {
    const t = this.totalValidations;
    return t > 0 ? Math.round(((this.stats.confirmes||0)/t)*100) : 0;
  }

  get pctFemmes(): number {
    const t = this.stats.patientsInscrits || 1;
    return Math.round(((this.stats.femmes||0)/t)*100);
  }

  get pctHommes(): number {
    const t = this.stats.patientsInscrits || 1;
    return Math.round(((this.stats.hommes||0)/t)*100);
  }

  // Mini sparkline SVG points
  sparkline(values: number[]): string {
    if (!values.length) return '';
    const max = Math.max(...values) || 1;
    const w = 80, h = 30;
    const pts = values.map((v, i) => `${(i/(values.length-1))*w},${h - (v/max)*h}`);
    return pts.join(' ');
  }

  get analysesSparkline(): number[] { return [2,4,3,6,5,8,7,this.stats.totalExamens||9]; }
  get patientsSparkline(): number[]  { return [1,2,2,3,3,4,4,this.stats.patientsInscrits||5]; }
  get attendeSparkline(): number[]   { return [3,2,4,2,5,3,4,this.stats.enAttente||3]; }
  get anomaliesSparkline(): number[] { return [1,2,1,3,2,4,3,this.stats.anomaliesDetectees||4]; }
}
