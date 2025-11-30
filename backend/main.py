from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import shutil
import os
import uuid
from typing import Dict
from datetime import datetime

from video_processor import extract_frames, detect_anomalies
from llm_service import summarize_bug

app = FastAPI(title="TIA Portal Bug Detector")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for task status (replace with database in production)
tasks: Dict[str, Dict] = {}

UPLOAD_DIR = "uploads"
REPORTS_DIR = "reports"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

def process_video_task(task_id: str, video_path: str):
    try:
        tasks[task_id]["status"] = "processing"
        
        # 1. Extract Frames
        frames = extract_frames(video_path, interval=2) # Extract every 2 seconds
        tasks[task_id]["progress"] = "Frames extracted"
        
        # 2. Detect Anomalies
        anomalies = detect_anomalies(frames)
        # Convert numpy arrays to lists for JSON serialization
        anomalies_serializable = []
        for anomaly in anomalies:
            anomalies_serializable.append({
                "frame_index": anomaly["frame_index"],
                "text": anomaly["text"],
                "reason": anomaly["reason"]
            })
        tasks[task_id]["anomalies"] = anomalies_serializable
        tasks[task_id]["progress"] = "Anomalies detected"
        
        # 3. Summarize with LLM
        if anomalies:
            title, description = summarize_bug(anomalies)
            tasks[task_id]["bug_report"] = {
                "title": title,
                "description": description
            }
            
            # 4. Generate text file
            report_content = f"""TIA Portal Bug Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
============================================================

Title: {title}

Description:
{description}

============================================================
Detected Anomalies ({len(anomalies)}):
"""
            for i, anomaly in enumerate(anomalies, 1):
                report_content += f"\n{i}. Frame {anomaly['frame_index']}: {anomaly['reason']}\n"
                report_content += f"   Text: {anomaly['text'][:200]}...\n"
            
            report_filename = f"bug_report_{task_id}.txt"
            report_path = os.path.join(REPORTS_DIR, report_filename)
            
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(report_content)
            
            tasks[task_id]["report_file"] = report_filename
        else:
            tasks[task_id]["bug_report"] = None
            
        tasks[task_id]["status"] = "completed"
        
    except Exception as e:
        tasks[task_id]["status"] = "failed"
        tasks[task_id]["error"] = str(e)
    finally:
        # Cleanup video file
        if os.path.exists(video_path):
            os.remove(video_path)

@app.post("/upload")
async def upload_video(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    task_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{task_id}_{file.filename}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    tasks[task_id] = {
        "status": "pending",
        "filename": file.filename
    }
    
    background_tasks.add_task(process_video_task, task_id, file_path)
    
    return {"task_id": task_id}

@app.get("/status/{task_id}")
async def get_status(task_id: str):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]

@app.get("/download-report/{filename}")
async def download_report(filename: str):
    file_path = os.path.join(REPORTS_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report not found")
    return FileResponse(
        file_path,
        media_type="text/plain",
        filename=filename
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
