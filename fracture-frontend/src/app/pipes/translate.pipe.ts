import { Pipe, PipeTransform, ChangeDetectorRef, OnDestroy } from '@angular/core';
import { I18nService } from '../services/i18n.service';

@Pipe({
  name: 'translate',
  standalone: true,
  pure: false // Important pour la réactivité
})
export class CustomTranslatePipe implements PipeTransform, OnDestroy {
  private languageChangeListener: any;

  constructor(
    private i18n: I18nService,
    private cdr: ChangeDetectorRef
  ) {
    // Écouter les changements de langue
    this.languageChangeListener = () => {
      this.cdr.markForCheck();
    };
    window.addEventListener('languagechange', this.languageChangeListener);
  }

  ngOnDestroy() {
    window.removeEventListener('languagechange', this.languageChangeListener);
  }

  transform(key: string): string {
    return this.i18n.translate(key);
  }
}
