import os
import time
from tqdm import tqdm
from typing import List
from app.services.transcriber import TranscriptionService
from app.services.translator import TranslationService
from app.services.video_processor import VideoProcessor
from app.utils.srt_formatter import SRTFormatter
from app.utils.estimation import TimeEstimator

class BatchSubtitleManager:
    """
    Manages the mass processing of video files with progress tracking,
    time estimation, and user confirmation.
    """

    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = input_dir
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        print("🤖 Initializing AI Models (this may take a moment)...")
        self.transcriber = TranscriptionService(model_name="base")
        self.translator = TranslationService(source="en", target="pl")
        self.video_proc = VideoProcessor()
        self.formatter = SRTFormatter()

    def get_files(self) -> List[str]:
        """Returns a list of supported video files from the input directory."""
        valid_ext = ('.mp4', '.mkv', '.avi', '.mov')
        return [f for f in os.listdir(self.input_dir) if f.lower().endswith(valid_ext)]

    def process_all(self):
        """
        Main entry point for batch processing. 
        Includes estimation, confirmation, and progress bar.
        """
        files = self.get_files()
        if not files:
            print("❌ No videos found in 'input_videos/' folder.")
            return

        # Prepare full paths for duration checking
        full_paths = [os.path.join(self.input_dir, f) for f in files]
        
        print("⏳ Analyzing files to estimate time...")
        est_seconds = TimeEstimator.estimate_batch_time(full_paths)
        
        print(f"\n--- 📦 BATCH PROCESSOR ---")
        print(f"📁 Files: {len(files)}")
        print(f"🕒 Total video length: ~{est_seconds // 48} min") # approx
        print(f"⏳ Estimated processing: ~{est_seconds // 60} minutes.")
        
        # User Confirmation
        confirm = input("🚀 Do you want to proceed? (y/n): ")
        if confirm.lower() != 'y':
            print("Aborted by user.")
            return

        print("\nProcessing started...")
        # tqdm creates a persistent progress bar at the bottom
        for filename in tqdm(files, desc="Total Batch Progress", unit="file"):
            start_time = time.time()
            
            # Using tqdm.write to print status without breaking the progress bar
            tqdm.write(f"▶️ Current task: {filename}")
            self._process_single_file(filename)
            
            elapsed = (time.time() - start_time) / 60
            tqdm.write(f"✅ Finished {filename} in {elapsed:.1f} min.\n")

    def _process_single_file(self, filename: str):
        """Internal pipeline for a single file."""
        in_path = os.path.join(self.input_dir, filename)
        name = os.path.splitext(filename)[0]
        
        # 1. Transcription
        tqdm.write("   [1/3] Transcribing English audio...")
        segs_en = self.transcriber.transcribe(in_path)
        en_srt = os.path.join(self.output_dir, f"{name}_en.srt")
        with open(en_srt, "w", encoding="utf-8") as f:
            f.write(self.formatter.segments_to_srt(segs_en))

        # 2. Translation
        tqdm.write("   [2/3] Translating to Polish...")
        texts_en = [s['text'] for s in segs_en]
        texts_pl = self.translator.translate_batch(texts_en)
        
        segs_pl = []
        for i, s in enumerate(segs_en):
            new_s = s.copy()
            new_s['text'] = texts_pl[i]
            segs_pl.append(new_s)

        pl_srt = os.path.join(self.output_dir, f"{name}_pl.srt")
        with open(pl_srt, "w", encoding="utf-8") as f:
            f.write(self.formatter.segments_to_srt(segs_pl))

        # 3. Merging
        tqdm.write("   [3/3] Merging into final MKV file...")
        out_vid = os.path.join(self.output_dir, f"{name}_subtitled.mkv")
        self.video_proc.embed_subtitles(in_path, en_srt, pl_srt, out_vid)