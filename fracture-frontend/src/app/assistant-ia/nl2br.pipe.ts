import { Pipe, PipeTransform } from '@angular/core';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';

@Pipe({
  name: 'nl2br',
  standalone: true
})
export class Nl2brPipe implements PipeTransform {
  constructor(private sanitizer: DomSanitizer) {}

  transform(value: string): SafeHtml {
    if (!value) return '';
    
    // Convertir les retours à la ligne en <br>
    const withBreaks = value.replace(/\n/g, '<br>');
    
    // Sanitizer pour éviter les injections XSS
    return this.sanitizer.sanitize(1, withBreaks) || '';
  }
}
