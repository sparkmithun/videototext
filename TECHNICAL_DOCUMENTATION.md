# TIA Portal Bug Detector - Technical Documentation

## Overview
This tool automatically analyzes TIA Portal video recordings to detect bugs and errors using computer vision, OCR (Optical Character Recognition), and LLM-based text analysis. It generates comprehensive bug reports as downloadable text files.

## Architecture Components

### 1. Video Processing Pipeline

#### Frame Extraction
**File**: `backend/video_processor.py` → `extract_frames()`

**How it works**:
- Uses OpenCV (`cv2.VideoCapture`) to read video files
- Extracts frames at configurable intervals (default: every 2 seconds)
- Converts frames from BGR to RGB color space for processing
- Returns an array of frame images for further analysis

**Key Parameters**:
- `video_path`: Path to the uploaded video file
- `interval`: Time interval in seconds between extracted frames
- **Output**: List of RGB image frames

```python
# Pseudocode
1. Open video with cv2.VideoCapture
2. Calculate FPS (frames per second)
3. Calculate frame_interval = FPS * interval_seconds
4. Loop through video:
   - Read frame
   - If current_frame % frame_interval == 0:
     - Convert BGR to RGB
     - Add to frames list
5. Return frames
```

---

### 2. Anomaly Detection

#### Text-based Error Detection (OCR)
**File**: `backend/video_processor.py` → `detect_anomalies()`

**Technologies Used**:
- **Tesseract OCR** (via `pytesseract`): Extracts text from images
- **PIL (Python Imaging Library)**: Image preprocessing

**How it works**:
1. For each extracted frame:
   - Convert numpy array to PIL Image
   - Run Tesseract OCR to extract all visible text
   - Search for error keywords: `["error", "fault", "exception", "failed", "critical", "stop"]`
   - If keywords found, flag frame as anomaly

**OCR Process**:
```
Frame (RGB) → PIL Image → Tesseract Engine → Text String → Keyword Analysis
```

---

#### Visual Error Detection (Red Region Detection)
**File**: `backend/video_processor.py` → `detect_anomalies()`

**Computer Vision Technique**: Color segmentation using HSV color space

**How it works**:
1. Convert frame from RGB to HSV (Hue, Saturation, Value)
2. Define red color ranges in HSV:
   - Lower red: H=0-10, S=70-255, V=50-255
   - Upper red: H=170-180, S=70-255, V=50-255
3. Create binary masks for red regions
4. Count red pixels and calculate ratio: `red_pixels / total_pixels`
5. If ratio > 1% threshold, flag as potential error indicator

**Why HSV?**: TIA Portal often displays errors with red banners or icons. HSV color space is more robust for color detection than RGB.

```python
# Pseudocode
1. Convert frame to HSV color space
2. Create mask for lower red range (0-10°)
3. Create mask for upper red range (170-180°)
4. Combine both masks
5. Count non-zero pixels in mask
6. If (red_pixels / total_pixels) > 0.01:
   - Flag as anomaly
```

---

### 3. LLM Integration

#### Google Gemini API
**File**: `backend/llm_service.py` → `summarize_bug()`

**Purpose**: Converts raw anomaly data into human-readable bug reports

**How it works**:
1. Collect all detected anomalies (text + visual indicators)
2. Format context with frame numbers, reasons, and extracted text
3. Send request to Google Gemini API using `google-generativeai` library
4. Gemini generates:
   - Concise bug title
   - Detailed description with root cause analysis
5. Parse Gemini response to extract title and description

**API Usage**:
```python
model = genai.GenerativeModel('gemini-pro')
response = model.generate_content(prompt)
content = response.text
```

**Environment Variables**:
- `GEMINI_API_KEY`: Google Gemini API Key

---

### 4. Mouse Click Detection (Future Feature)

**Status**: Not yet implemented. Planned for future releases.

**Proposed Approach**:

#### Option 1: Video Analysis
- Extract consecutive frames
- Use OpenCV template matching to detect cursor changes
- Identify click events by:
  - Cursor icon change (arrow → hand)
  - Visual feedback (button press, ripple effects)
  - Motion analysis (cursor position stability)

#### Option 2: Screen Recording Metadata
- If video includes mouse event metadata (e.g., OBS Studio, Camtasia)
- Parse metadata to extract click timestamps
- Correlate with frame numbers

#### Option 3: ML-based Detection
- Train a CNN model on labeled data:
  - Input: Frame sequences
  - Output: Click event probability
- Use libraries: TensorFlow, PyTorch

**Proposed Implementation**:
```python
def detect_mouse_clicks(frames):
    clicks = []
    for i in range(1, len(frames)):
        # Compare consecutive frames
        diff = cv2.absdiff(frames[i-1], frames[i])
        # Detect cursor region changes
        # Apply template matching for cursor icons
        # If click detected:
        clicks.append({
            "frame_index": i,
            "timestamp": i * interval,
            "cursor_position": (x, y)
        })
    return clicks
```

---

## Data Flow Diagram

```
[User uploads video]
       ↓
[FastAPI /upload endpoint]
       ↓
[Background task: process_video_task()]
       ↓
┌─────────────────────────────────────┐
│  1. Extract Frames (OpenCV)        │
│     - Read video                    │
│     - Extract frames every 2s       │
└─────────────────────────────────────┘
       ↓
┌─────────────────────────────────────┐
│  2. Detect Anomalies               │
│     a) OCR (Tesseract)             │
│        - Extract text               │
│        - Search error keywords      │
│     b) Color Detection (OpenCV)    │
│        - Detect red regions         │
└─────────────────────────────────────┘
       ↓
┌─────────────────────────────────────┐
│  3. LLM Summarization              │
│     - Format anomaly context        │
│     - Request custom LLM API        │
│     - Parse title & description     │
└─────────────────────────────────────┘
       ↓
┌─────────────────────────────────────┐
│  4. Generate Report File           │
│     - Create formatted .txt         │
│     - Save to /reports directory    │
└─────────────────────────────────────┘
       ↓
[Return task_id to frontend]
       ↓
[User downloads bug_report.txt]
```

---

## Models and Libraries Used

| Component | Library/Model | Purpose |
|-----------|---------------|---------|
| Video Processing | OpenCV (`cv2`) | Frame extraction, color detection |
| OCR | Tesseract OCR | Text extraction from images |
| Image Handling | PIL (Pillow) | Image format conversion |
| Color Analysis | NumPy + OpenCV | HSV color space conversion, masking |
| LLM | Google Gemini Pro | Bug summarization and description |
| Backend Framework | FastAPI | RESTful API endpoints |
| Frontend Framework | Angular 17 | User interface |

---

## File Structure

```
video-text/
├── backend/
│   ├── main.py                 # FastAPI app, endpoints
│   ├── video_processor.py      # Frame extraction, anomaly detection
│   ├── llm_service.py          # LLM integration
│   ├── requirements.txt        # Python dependencies
│   └── azure_devops.py         # (Deprecated, kept for future use)
├── frontend/
│   └── src/app/
│       ├── core/services/
│       │   └── api.service.ts  # HTTP client
│       └── features/
│           ├── dashboard/      # Upload component
│           └── report/         # Report display component
├── uploads/                    # Temporary video storage
├── reports/                    # Generated bug reports (.txt)
└── .env                        # Configuration (LLM API keys, Tesseract path)
```

---

## Configuration

### Environment Variables (`.env`)
```env
GEMINI_API_KEY=your_gemini_api_key
TESSERACT_CMD_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
```

---

## Future Enhancements

1. **Mouse Click Detection**: Implement computer vision-based click detection
2. **Enhanced OCR**: Use EasyOCR or PaddleOCR for better accuracy
3. **Azure DevOps Integration**: Restore automatic bug creation in TFS
4. **Screenshot Attachments**: Attach anomaly frame images to bug reports
5. **Machine Learning**: Train custom CNN for TIA Portal-specific error patterns
6. **Real-time Processing**: Stream video processing for live monitoring

---

## Performance Considerations

- **Frame Interval**: Reduce to 1s for more thorough analysis (trades off speed)
- **Video Resolution**: Higher resolution improves OCR accuracy but increases processing time
- **LLM Timeout**: Set to 30s to handle large anomaly contexts
- **Concurrency**: Uses FastAPI BackgroundTasks for async processing

---

## Troubleshooting

### OCR Issues
- **Problem**: Text not detected
- **Solution**: Ensure Tesseract is installed and `TESSERACT_CMD_PATH` is correct
- **Tip**: Test with `tesseract --version` in terminal

### LLM Errors
- **Problem**: 401 Unauthorized or API Error
- **Solution**: Verify `GEMINI_API_KEY` is valid
- **Problem**: Quota exceeded
- **Solution**: Check your Google Cloud project quota and billing

### Red Region False Positives
- **Problem**: Non-error red elements flagged
- **Solution**: Adjust threshold in `detect_anomalies()` (line: `if red_ratio > 0.01`)
