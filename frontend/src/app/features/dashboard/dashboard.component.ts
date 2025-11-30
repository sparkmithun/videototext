import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { ApiService } from '../../core/services/api.service';
import { LucideAngularModule, Upload, FileVideo, Loader2 } from 'lucide-angular';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, LucideAngularModule],
  template: `
    <div class="flex flex-col items-center gap-8 py-12">
      <h1 class="text-5xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-emerald-400">
        Automated Bug Reporting
      </h1>
      <p class="text-slate-400 text-center max-w-lg">
        Upload your TIA Portal screen recording. We'll detect errors, summarize them, and create a bug report in Azure DevOps.
      </p>

      <div class="w-full max-w-md p-8 bg-slate-900/50 border border-slate-800 rounded-2xl backdrop-blur-sm">
        <div *ngIf="!taskId; else processingTpl" class="flex flex-col gap-4">
          <label class="flex flex-col items-center justify-center w-full h-32 border-2 border-slate-700 border-dashed rounded-lg cursor-pointer hover:bg-slate-800/50 transition-colors">
            <div class="flex flex-col items-center justify-center pt-5 pb-6">
              <lucide-icon name="upload" class="w-8 h-8 mb-3 text-slate-400"></lucide-icon>
              <p class="mb-2 text-sm text-slate-400">
                <span class="font-semibold">Click to upload</span> or drag and drop
              </p>
              <p class="text-xs text-slate-500">MP4, AVI, MOV (MAX. 100MB)</p>
            </div>
            <input type="file" class="hidden" accept="video/*" (change)="onFileSelected($event)" />
          </label>
          
          <div *ngIf="file" class="flex items-center gap-2 text-sm text-emerald-400">
            <lucide-icon name="file-video" class="w-4 h-4"></lucide-icon>
            {{ file.name }}
          </div>

          <button
            (click)="upload()"
            [disabled]="!file || uploading"
            class="w-full py-3 px-4 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg font-medium transition-colors"
          >
            {{ uploading ? "Uploading..." : "Start Analysis" }}
          </button>
        </div>

        <ng-template #processingTpl>
          <div class="flex flex-col items-center gap-6 py-8">
            <lucide-icon name="loader-2" class="w-12 h-12 text-blue-500 animate-spin"></lucide-icon>
            <div class="text-center space-y-2">
              <h3 class="text-xl font-semibold">Analyzing Video</h3>
              <p class="text-slate-400">{{ progress || "Processing..." }}</p>
            </div>
          </div>
        </ng-template>
      </div>
    </div>
  `
})
export class DashboardComponent {
  file: File | null = null;
  uploading = false;
  taskId: string | null = null;
  progress = '';

  constructor(private api: ApiService, private router: Router) {}

  onFileSelected(event: any) {
    if (event.target.files && event.target.files[0]) {
      this.file = event.target.files[0];
    }
  }

  upload() {
    if (!this.file) return;
    this.uploading = true;
    
    this.api.uploadVideo(this.file).subscribe({
      next: (res) => {
        this.taskId = res.task_id;
        this.pollStatus(this.taskId!);
      },
      error: (err) => {
        console.error(err);
        this.uploading = false;
        alert('Upload failed');
      }
    });
  }

  pollStatus(id: string) {
    const interval = setInterval(() => {
      this.api.getStatus(id).subscribe({
        next: (data) => {
          this.progress = data.progress;
          if (data.status === 'completed') {
            clearInterval(interval);
            localStorage.setItem('bugReport', JSON.stringify(data));
            this.router.navigate(['/report']);
          } else if (data.status === 'failed') {
            clearInterval(interval);
            alert(`Processing failed: ${data.error}`);
            this.taskId = null;
            this.uploading = false;
          }
        },
        error: () => clearInterval(interval)
      });
    }, 2000);
  }
}
