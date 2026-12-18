import { Component, OnInit, ViewChild, ElementRef, ChangeDetectorRef, NgZone } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';
import { CustomTranslatePipe } from '../pipes/translate.pipe';
import { ChatService, Conversation, Message } from '../services/chat.service';
import { Nl2brPipe } from './nl2br.pipe';

@Component({
  selector: 'app-assistant-ia',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, CustomTranslatePipe, Nl2brPipe],
  templateUrl: './assistant-ia.html',
  styleUrls: ['./assistant-ia.scss']
})
export class AssistantIaComponent implements OnInit {
  @ViewChild('messagesContainer') messagesContainer!: ElementRef;
  @ViewChild('fileInput') fileInput!: ElementRef<HTMLInputElement>;

  conversations: Conversation[] = [];
  currentConversation: Conversation | null = null;
  messages: Message[] = [];
  
  messageText = '';
  selectedImages: string[] = [];
  imageFiles: File[] = [];
  
  loading = false;
  sending = false;
  
  userId = 0;
  
  // Pour gérer le retour
  returnToAnalysis = false;
  examenId: number | null = null;

  constructor(
    private chatService: ChatService,
    private route: ActivatedRoute,
    private router: Router,
    private cdr: ChangeDetectorRef,
    private ngZone: NgZone
  ) {}

  ngOnInit() {
    this.userId = parseInt(localStorage.getItem('userId') || '0');
    if (!this.userId) {
      window.location.href = '/auth/login';
      return;
    }
    this.loadConversations();
    
    // Vérifier si une conversation est passée en paramètre
    this.route.queryParams.subscribe(params => {
      // Vérifier si on vient d'une analyse
      if (params['examenId']) {
        this.examenId = parseInt(params['examenId']);
        this.returnToAnalysis = true;
      }
      
      if (params['conversationId']) {
        const convId = parseInt(params['conversationId']);
        this.loadMessages(convId);
        // Attendre que les conversations soient chargées pour sélectionner la bonne
        setTimeout(() => {
          const conv = this.conversations.find(c => c.id === convId);
          if (conv) {
            this.currentConversation = conv;
            // Si la conversation a un examen_id, on peut retourner vers l'analyse
            if (conv.examen_id) {
              this.examenId = conv.examen_id;
              this.returnToAnalysis = true;
            }
          }
        }, 500);
      }
    });
  }
  
  // ── NAVIGATION RETOUR ────────────────────────────────────────────────────
  
  goBack() {
    if (this.returnToAnalysis && this.examenId) {
      // Retourner vers la page d'analyse avec l'examen
      this.router.navigate(['/analyses'], { queryParams: { examen_id: this.examenId } });
    } else {
      // Retourner vers le dashboard
      this.router.navigate(['/dashboard']);
    }
  }

  // ── CONVERSATIONS ────────────────────────────────────────────────────────
  
  loadConversations() {
    this.loading = true;
    this.chatService.listConversations(this.userId).subscribe({
      next: (convs) => {
        this.conversations = convs;
        this.loading = false;
        this.cdr.detectChanges();
      },
      error: (err) => {
        console.error('Erreur chargement conversations:', err);
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  selectConversation(conv: Conversation) {
    this.currentConversation = conv;
    this.loadMessages(conv.id);
  }

  loadMessages(conversationId: number) {
    this.loading = true;
    this.chatService.getConversation(conversationId).subscribe({
      next: (conv) => {
        this.messages = conv.messages || [];
        this.loading = false;
        this.cdr.detectChanges();
        setTimeout(() => this.scrollToBottom(), 100);
      },
      error: (err) => {
        console.error('Erreur chargement messages:', err);
        this.loading = false;
        this.cdr.detectChanges();
      }
    });
  }

  newConversation() {
    this.currentConversation = null;
    this.messages = [];
    this.messageText = '';
    this.selectedImages = [];
    this.imageFiles = [];
  }

  deleteConversation(conv: Conversation, event: Event) {
    event.stopPropagation();
    event.preventDefault();
    
    if (!confirm(`Supprimer la conversation "${conv.title}" ?`)) return;
    
    // Désactiver le bouton pendant la suppression
    const button = event.target as HTMLElement;
    button.style.pointerEvents = 'none';
    
    this.chatService.deleteConversation(conv.id).subscribe({
      next: () => {
        this.conversations = this.conversations.filter(c => c.id !== conv.id);
        if (this.currentConversation?.id === conv.id) {
          this.newConversation();
        }
        this.cdr.detectChanges();
      },
      error: (err) => {
        console.error('Erreur suppression:', err);
        button.style.pointerEvents = 'auto';
        
        // Si 404, la conversation n'existe plus, on la retire quand même
        if (err.status === 404) {
          this.conversations = this.conversations.filter(c => c.id !== conv.id);
          if (this.currentConversation?.id === conv.id) {
            this.newConversation();
          }
          this.cdr.detectChanges();
        } else {
          alert('Erreur lors de la suppression');
        }
      }
    });
  }

  // ── MESSAGES ─────────────────────────────────────────────────────────────
  
  async sendMessage() {
    if (!this.messageText.trim() && this.selectedImages.length === 0) return;
    
    this.sending = true;
    
    // Si pas de conversation, en créer une
    if (!this.currentConversation) {
      this.chatService.createConversation(this.userId, {
        title: this.messageText.substring(0, 50)
      }).subscribe({
        next: (conv) => {
          this.currentConversation = conv;
          this.conversations.unshift(conv);
          this.messages = [];
          this.cdr.detectChanges();
          this.sendMessageToConversation();
        },
        error: (err) => {
          console.error('Erreur création conversation:', err);
          this.sending = false;
          alert('Erreur lors de la création de la conversation');
        }
      });
    } else {
      this.sendMessageToConversation();
    }
  }

  private sendMessageToConversation() {
    if (!this.currentConversation) return;
    
    console.log('🚀 Début envoi message...');
    
    this.sending = true;
    
    const data = {
      content: this.messageText,
      images: this.selectedImages.length > 0 ? this.selectedImages : undefined
    };
    
    console.log('📤 Envoi message:', data);
    
    // Sauvegarder le texte et les images avant de les vider
    const textToSend = this.messageText;
    const imagesToSend = [...this.selectedImages];
    
    // Vider immédiatement pour permettre une nouvelle saisie
    this.messageText = '';
    this.selectedImages = [];
    this.imageFiles = [];
    
    // Ajouter le message utilisateur immédiatement pour l'UI
    const userMsg: Message = {
      id: Date.now(), // ID temporaire unique
      role: 'user',
      content: textToSend,
      images: imagesToSend,
      created_at: new Date().toISOString()
    };
    
    // Utiliser NgZone pour s'assurer qu'Angular détecte les changements
    this.ngZone.run(() => {
      this.messages = [...this.messages, userMsg];
      console.log('✅ Message user ajouté, total messages:', this.messages.length);
    });
    
    // Ajouter un placeholder pour le message assistant
    const placeholderId = Date.now() + 1;
    const assistantPlaceholder: Message = {
      id: placeholderId,
      role: 'assistant',
      content: 'Génération de la réponse...',
      created_at: new Date().toISOString()
    };
    
    this.ngZone.run(() => {
      this.messages = [...this.messages, assistantPlaceholder];
      console.log('✅ Placeholder ajouté, total messages:', this.messages.length);
      setTimeout(() => this.scrollToBottom(), 100);
    });
    
    this.chatService.sendMessage(this.currentConversation.id, data).subscribe({
      next: (response) => {
        console.log('✅ Réponse reçue du serveur:', response);
        
        this.ngZone.run(() => {
          // Supprimer les messages temporaires et ajouter les vrais
          this.messages = this.messages.filter(m => 
            m.id !== userMsg.id && m.id !== placeholderId
          );
          
          this.messages = [...this.messages, response.user_message, response.assistant_message];
          
          console.log('✅ Messages mis à jour, total:', this.messages.length);
          console.log('📝 Dernier message:', this.messages[this.messages.length - 1]);
          
          this.sending = false;
          setTimeout(() => this.scrollToBottom(), 200);
        });
        
        // Recharger la liste des conversations pour mettre à jour le titre
        this.loadConversations();
      },
      error: (err) => {
        console.error('❌ Erreur envoi message:', err);
        
        this.ngZone.run(() => {
          // Retirer les messages temporaires
          this.messages = this.messages.filter(m => 
            m.id !== userMsg.id && m.id !== placeholderId
          );
          
          // Restaurer le texte
          this.messageText = textToSend;
          this.selectedImages = imagesToSend;
          
          this.sending = false;
        });
        
        alert('Erreur lors de l\'envoi du message: ' + (err.error?.detail || err.message));
      }
    });
  }

  // ── PDF ──────────────────────────────────────────────────────────────────

  uploadPDF(event: Event) {
    const input = event.target as HTMLInputElement;
    if (!input.files || !input.files[0]) return;
    const file = input.files[0];
    if (!file.name.endsWith('.pdf')) { alert('Seuls les fichiers PDF sont acceptés'); return; }

    this.sending = true;
    this.cdr.detectChanges();

    const formData = new FormData();
    formData.append('file', file);

    this.chatService.uploadPDF(this.userId, formData).subscribe({
      next: (res: any) => {
        // Ouvrir la conversation créée
        this.chatService.getConversation(res.conversation_id).subscribe({
          next: (conv: any) => {
            this.currentConversation = conv;
            this.messages = conv.messages || [];
            this.conversations.unshift({ ...conv, message_count: 2 });
            this.sending = false;
            this.cdr.detectChanges();
            setTimeout(() => this.scrollToBottom(), 100);
          }
        });
      },
      error: (err: any) => {
        this.sending = false;
        alert('Erreur : ' + (err.error?.detail || 'Impossible de lire le PDF'));
        this.cdr.detectChanges();
      }
    });
    input.value = '';
  }

  // ── IMAGES ───────────────────────────────────────────────────────────────
  
  triggerFileInput() {
    this.fileInput.nativeElement.click();
  }

  async onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    if (!input.files) return;
    
    for (let i = 0; i < input.files.length; i++) {
      const file = input.files[i];
      if (!file.type.startsWith('image/')) continue;
      
      this.imageFiles.push(file);
      
      // Convertir en base64
      const base64 = await this.fileToBase64(file);
      this.selectedImages.push(base64);
    }
  }

  removeImage(index: number) {
    this.selectedImages.splice(index, 1);
    this.imageFiles.splice(index, 1);
  }

  private fileToBase64(file: File): Promise<string> {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result as string);
      reader.onerror = reject;
      reader.readAsDataURL(file);
    });
  }

  // ── HELPERS ──────────────────────────────────────────────────────────────
  
  private scrollToBottom() {
    if (this.messagesContainer) {
      this.messagesContainer.nativeElement.scrollTop = 
        this.messagesContainer.nativeElement.scrollHeight;
    }
  }

  onEnter(event: KeyboardEvent) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.sendMessage();
    }
  }

  formatDate(dateStr: string): string {
    const date = new Date(dateStr);
    const now = new Date();
    const diff = now.getTime() - date.getTime();
    const hours = Math.floor(diff / (1000 * 60 * 60));
    
    if (hours < 1) return 'À l\'instant';
    if (hours < 24) return `Il y a ${hours}h`;
    
    const days = Math.floor(hours / 24);
    if (days < 7) return `Il y a ${days}j`;
    
    return date.toLocaleDateString('fr-FR');
  }

  // Méthodes pour les suggestions
  setSuggestion1() {
    this.messageText = 'Quels sont les types de fractures les plus fréquents ?';
    this.sendMessage();
  }

  setSuggestion2() {
    this.messageText = 'Comment identifier une fracture sur une radiographie ?';
    this.sendMessage();
  }

  setSuggestion3() {
    this.messageText = 'Quelles sont les complications possibles d\'une fracture ?';
    this.sendMessage();
  }
}
