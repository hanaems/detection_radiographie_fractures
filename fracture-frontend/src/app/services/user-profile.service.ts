import { Injectable } from '@angular/core';
import { BehaviorSubject } from 'rxjs';

export interface UserProfile {
  firstName: string;
  lastName: string;
  speciality: string;
  photo: string | null;
}

@Injectable({
  providedIn: 'root'
})
export class UserProfileService {
  private profileSubject = new BehaviorSubject<UserProfile | null>(null);
  public profile$ = this.profileSubject.asObservable();

  updateProfile(profile: UserProfile) {
    this.profileSubject.next(profile);
    
    // Sauvegarder dans localStorage pour persistance
    localStorage.setItem('userFirstName', profile.firstName);
    localStorage.setItem('userLastName', profile.lastName);
    localStorage.setItem('userSpeciality', profile.speciality);
    if (profile.photo) {
      localStorage.setItem('userPhoto', profile.photo);
    } else {
      localStorage.removeItem('userPhoto');
    }
  }

  getCurrentProfile(): UserProfile | null {
    return this.profileSubject.value;
  }
}
