# 🎬 AI Video Subtitle Suite (Local & Batch)

Professional tool for automated, local speech transcription and translation of video files with NVIDIA GPU (CUDA) acceleration.

## 🌟 Key Features
* **Interactive Source Selection:** Process default folder (`input_videos/`), custom folder, or a single video file (with Drag & Drop support).
* **Model Quality Selection:** Choose between Whisper models (`base`, `small`, `medium`, `large-v3`).
* **GPU Acceleration (CUDA):** Utilizes NVIDIA GPU with FP16 precision for ultra-fast transcription.
* **Dual Subtitles:** Generates both English (original) and Polish (translated) `.srt` files.
* **Lossless Video Merging:** Embeds both subtitle tracks directly into a final `.mkv` container using FFmpeg.
* **History & Logging:** Detailed tracking of all processed files in `history.txt` and technical diagnostics in `app.log`.
* **Privacy First:** 100% local execution. No data ever leaves your machine.

---

## 🛠 Prerequisites
1. **Python 3.10+**
2. **NVIDIA GPU** (recommended with CUDA drivers installed) or CPU fallback.
3. **FFmpeg** (automatically detected from Python environment).

---

## 🚀 Quick Start

### 1. Activate Virtual Environment
Open your terminal in the project directory:

**Windows (PowerShell):**
```powershell
.venv\Scripts\Activate.ps1
```

**Windows (CMD / Git Bash):**
```bash
source .venv/Scripts/activate
# or in CMD:
.venv\Scripts\activate.bat
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Program

#### Interactive Mode (Recommended)
Simply run:
```bash
python main.py
```
You will be prompted to:
1. Select source (`input_videos/`, custom folder, or specific video file).
2. Select Whisper model (`base`, `small`, `medium`, `large-v3`).
3. Confirm estimated processing time.

#### CLI Mode (Direct Path)
You can also specify a file or directory directly from the command line:
```bash
# Process a single video
python main.py "D:\Movies\video.mp4" --model medium

# Process a custom folder
python main.py "D:\Series\Season 1" --model base
```

---

## 📜 History & Logging
- **`history.txt`**: Human-readable record of each processed file (date, filename, video duration, processing time, hardware used, status, output paths).
- **`app.log`**: Detailed technical execution logs.

---

## 📂 Output Structure
All generated files are saved in the `output/` directory (or specified `--output`):
- `filename_en.srt` – Transcribed English subtitles
- `filename_pl.srt` – Translated Polish subtitles
- `filename_subtitled.mkv` – Video with embedded English & Polish subtitle tracks