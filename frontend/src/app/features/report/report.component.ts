import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { ApiService } from '../../core/services/api.service';
import { LucideAngularModule, Bug, AlertTriangle, Download } from 'lucide-angular';

@Component({
  selector: 'app-report',
  standalone: true,
  imports: [CommonModule, LucideAngularModule],
  template: `
    <div class="max-w-6xl mx-auto space-y-8 py-8 px-4">
      <header class="flex items-center justify-between pb-6 border-b border-slate-800">
        <h1 class="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-emerald-400">
          Analysis Report
        </h1>
        <button
          (click)="router.navigate(['/'])"
          class="text-slate-400 hover:text-white transition-colors"
        >
          New Analysis
        </button>
      </header>

      <div *ngIf="result" class="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <!-- Left Column: Bug Details -->
        <div class="space-y-6">
          <div class="bg-slate-900/50 border border-slate-800 rounded-2xl p-6 backdrop-blur-sm">
            <h2 class="text-xl font-semibold mb-4 flex items-center gap-2">
              <lucide-icon name="bug" class="w-5 h-5 text-red-400"></lucide-icon>
              Generated Bug Report
            </h2>
            
            <div class="space-y-4">
              <div>
                <label class="text-xs uppercase tracking-wider text-slate-500 font-semibold">Title</label>
                <div class="mt-1 p-3 bg-slate-950 rounded border border-slate-800 text-lg font-medium">
                  {{ result.bug_report?.title || "No bug detected" }}
                </div>
              </div>
              
              <div>
                <label class="text-xs uppercase tracking-wider text-slate-500 font-semibold">Description</label>
                <div class="mt-1 p-3 bg-slate-950 rounded border border-slate-800 whitespace-pre-wrap text-slate-300 h-64 overflow-y-auto">
                  {{ result.bug_report?.description || "No description available." }}
                </div>
              </div>
            </div>

            <div class="mt-6 pt-6 border-t border-slate-800">
              <a
                *ngIf="result.report_file"
                [href]="getDownloadUrl()"
                download
                class="w-full py-3 px-4 bg-blue-600 hover:bg-blue-500 rounded-lg font-medium transition-colors flex items-center justify-center gap-2 text-white no-underline"
              >
                Download Bug Report
                <lucide-icon name="download" class="w-4 h-4"></lucide-icon>
              </a>
              
              <div *ngIf="!result.report_file" class="w-full py-3 px-4 bg-slate-800 text-slate-500 rounded-lg font-medium flex items-center justify-center gap-2">
                No report available
              </div>
            </div>
          </div>
        </div>

        <!-- Right Column: Detected Anomalies -->
        <div class="space-y-6">
          <div class="bg-slate-900/50 border border-slate-800 rounded-2xl p-6 backdrop-blur-sm h-full">
            <h2 class="text-xl font-semibold mb-4 flex items-center gap-2">
              <lucide-icon name="alert-triangle" class="w-5 h-5 text-yellow-400"></lucide-icon>
              Detected Anomalies ({{ result.anomalies?.length || 0 }})
            </h2>

            <div class="space-y-4 max-h-[600px] overflow-y-auto pr-2">
              <div *ngFor="let anomaly of result.anomalies" class="p-4 bg-slate-950 rounded border border-slate-800 hover:border-slate-700 transition-colors">
                <div class="flex items-center justify-between mb-2">
                  <span class="text-xs font-mono text-blue-400 bg-blue-400/10 px-2 py-1 rounded">
                    Frame {{ anomaly.frame_index }}
                  </span>
                  <span class="text-xs text-red-400 font-medium">
                    {{ anomaly.reason }}
                  </span>
                </div>
                <p class="text-sm text-slate-400 line-clamp-3">
                  "{{ anomaly.text }}"
                </p>
              </div>
              
              <div *ngIf="!result.anomalies?.length" class="text-center py-12 text-slate-500">
                No anomalies detected in the video.
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  `
})
export class ReportComponent implements OnInit {
  result: any = null;

  constructor(private api: ApiService, public router: Router) {}

  ngOnInit() {
    const data = localStorage.getItem('bugReport');
    if (data) {
      this.result = JSON.parse(data);
    } else {
      this.router.navigate(['/']);
    }
  }

  getDownloadUrl(): string {
    return this.api.downloadReport(this.result.report_file);
  }
}
