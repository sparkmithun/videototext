import cv2
import pytesseract
import numpy as np
import os
from PIL import Image

# Set Tesseract path if provided in env, otherwise assume it's in PATH
tesseract_cmd = os.getenv("TESSERACT_CMD_PATH")
if tesseract_cmd:
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

def extract_frames(video_path, interval=1):
    """
    Extracts frames from a video at a given interval (in seconds).
    """
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    
    if not cap.isOpened():
        print(f"Error opening video file: {video_path}")
        return []

    frame_interval = int(fps * interval)
    count = 0
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        if count % frame_interval == 0:
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frames.append(frame_rgb)
        
        count += 1
    
    cap.release()
    return frames

def detect_anomalies(frames):
    """
    Analyzes frames for text anomalies and visual indicators (red regions).
    Returns a list of dictionaries containing frame index, detected text, and anomaly score.
    """
    anomalies = []
    error_keywords = ["error", "fault", "exception", "failed", "critical", "stop"]
    
    for i, frame in enumerate(frames):  
        # OCR
        pil_image = Image.fromarray(frame)
        text = pytesseract.image_to_string(pil_image)
        lower_text = text.lower()
        
        found_keywords = [kw for kw in error_keywords if kw in lower_text]
        
        # Red color detection (simple heuristic for red error banners/icons)
        # Convert to HSV for better color segmentation
        hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)
        # Lower red mask (0-10)
        lower_red1 = np.array([0, 70, 50])
        upper_red1 = np.array([10, 255, 255])
        # Upper red mask (170-180)
        lower_red2 = np.array([170, 70, 50])
        upper_red2 = np.array([180, 255, 255])
        
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = mask1 + mask2
        
        red_pixels = cv2.countNonZero(mask)
        total_pixels = frame.shape[0] * frame.shape[1]
        red_ratio = red_pixels / total_pixels
        
        is_anomaly = False
        reason = []
        
        if found_keywords:
            is_anomaly = True
            reason.append(f"Keywords found: {', '.join(found_keywords)}")
            
        if red_ratio > 0.01: # Threshold for red content (1%)
            is_anomaly = True
            reason.append("Significant red region detected")
            
        if is_anomaly:
            anomalies.append({
                "frame_index": i,
                "text": text.strip(),
                "reason": "; ".join(reason),
                "image": frame # Keeping the image in memory might be heavy, consider saving to disk
            })
            
    return anomalies
