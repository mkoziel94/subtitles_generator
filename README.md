# 🎬 AI Video Subtitle Suite (Local & Batch)

Professional tool for automated, local transcription and translation of video files. 

## 🌟 Key Features
* **Batch Processing:** Scans an entire directory for video files.
* **Dual Subtitles:** Generates English (original) and Polish (translated) SRT files.
* **Video Integration:** Uses FFmpeg to embed subtitles into the final `.mkv` or `.mp4` file.
* **Smart Estimation:** Calculates approximate processing time before starting.
* **Privacy First:** 100% local execution. No data leaves your machine.

## 🛠 Prerequisites
1.  **Python 3.10+**
2.  **FFmpeg installed and in PATH** (Critical for video merging).
3.  **Hardware:** Works on CPU; NVIDIA GPU (CUDA) recommended for speed.

## 🚀 Quick Start
1.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
2.  **Place videos:** Drop your files into `/input_videos`.
3.  **Run:** ```bash
    python main.py
    ```

## 📂 Output Structure
The results are stored in the `/output` folder:
- `filename_en.srt` (English captions)
- `filename_pl.srt` (Polish translation)
- `filename_subtitled.mkv` (Video with both subtitle tracks embedded)