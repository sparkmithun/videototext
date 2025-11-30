import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private baseUrl = 'http://localhost:8000';

  constructor(private http: HttpClient) { }

  uploadVideo(file: File): Observable<any> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post(`${this.baseUrl}/upload`, formData);
  }

  getStatus(taskId: string): Observable<any> {
    return this.http.get(`${this.baseUrl}/status/${taskId}`);
  }

  downloadReport(filename: string): string {
    return `${this.baseUrl}/download-report/${filename}`;
  }
}
