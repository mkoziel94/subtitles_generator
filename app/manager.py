import os
import time
from tqdm import tqdm
from typing import List, Union, Optional
from app.services.transcriber import TranscriptionService
from app.services.translator import TranslationService
from app.services.video_processor import VideoProcessor
from app.utils.srt_formatter import SRTFormatter
from app.utils.estimation import TimeEstimator
from app.utils.history import HistoryLogger

VALID_EXTENSIONS = ('.mp4', '.mkv', '.avi', '.mov', '.webm', '.flv', '.wmv')

class BatchSubtitleManager:
    """
    Manages the mass or single processing of video files with progress tracking,
    time estimation, user confirmation, and history logging.
    """

    def __init__(
        self, 
        source: Union[str, List[str]], 
        output_dir: str,
        model_name: str = "base"
    ):
        """
        Args:
            source: Directory path, single video file path, or list of video file paths.
            output_dir: Directory where generated subtitles and videos are saved.
            model_name: Whisper model size ('base', 'small', 'medium', 'large-v3').
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        self.files = self._resolve_files(source)
        self.history_logger = HistoryLogger(
            history_file=os.path.join(os.getcwd(), "history.txt"),
            log_file=os.path.join(os.getcwd(), "app.log")
        )
        
        print(f"🤖 Initializing AI Models ({model_name} on CUDA/CPU)...")
        self.transcriber = TranscriptionService(model_name=model_name)
        self.translator = TranslationService(source="en", target="pl")
        self.video_proc = VideoProcessor()
        self.formatter = SRTFormatter()

    def _resolve_files(self, source: Union[str, List[str]]) -> List[str]:
        """Resolves full paths of all valid video files from source."""
        if isinstance(source, list):
            return [os.path.abspath(f) for f in source if os.path.isfile(f) and f.lower().endswith(VALID_EXTENSIONS)]
        
        if isinstance(source, str):
            clean_source = source.strip('"').strip("'").strip()
            if os.path.isfile(clean_source):
                return [os.path.abspath(clean_source)]
            elif os.path.isdir(clean_source):
                resolved = []
                for root, _, files in os.walk(clean_source):
                    for f in files:
                        if f.lower().endswith(VALID_EXTENSIONS):
                            resolved.append(os.path.abspath(os.path.join(root, f)))
                return resolved
        return []

    def process_all(self):
        """
        Main entry point for batch/single processing. 
        Includes estimation, confirmation, progress bar, and history logging.
        """
        if not self.files:
            print("❌ No valid video files found to process.")
            return

        print("\n⏳ Analyzing files to estimate time...")
        total_video_seconds = TimeEstimator.get_total_duration(self.files)
        est_seconds = TimeEstimator.estimate_processing_time(total_video_seconds)
        
        video_mins = int(total_video_seconds // 60)
        video_secs = int(total_video_seconds % 60)
        est_mins = int(est_seconds // 60)
        est_secs = int(est_seconds % 60)

        print(f"\n--- 📦 BATCH PROCESSOR ---")
        print(f"📁 Files to process: {len(self.files)}")
        print(f"🕒 Total video duration: ~{video_mins} min {video_secs} s")
        print(f"⏳ Estimated processing time: ~{est_mins} min {est_secs} s")
        print(f"📂 Output directory: {os.path.abspath(self.output_dir)}")
        
        # User Confirmation
        confirm = input("\n🚀 Do you want to proceed? (y/n): ")
        if confirm.lower() != 'y':
            print("Aborted by user.")
            return

        print("\n🚀 Processing started...\n")
        successful_count = 0
        failed_count = 0

        for file_path in tqdm(self.files, desc="Total Progress", unit="file"):
            filename = os.path.basename(file_path)
            start_time = time.time()
            tqdm.write(f"▶️ Processing: {filename}")

            try:
                outputs = self._process_single_file(file_path)
                elapsed = time.time() - start_time
                elapsed_min = elapsed / 60
                
                # Get video duration
                dur = TimeEstimator.get_video_duration(file_path)
                
                # Record in history.txt & app.log
                self.history_logger.record_entry(
                    file_path=file_path,
                    video_duration_seconds=dur,
                    elapsed_seconds=elapsed,
                    device_name=self.transcriber.device_description,
                    model_name=self.transcriber.model_name,
                    status="SUKCES",
                    outputs=outputs
                )
                
                tqdm.write(f"✅ Finished {filename} in {elapsed_min:.1f} min ({elapsed:.0f}s).\n")
                successful_count += 1
            except Exception as e:
                elapsed = time.time() - start_time
                dur = TimeEstimator.get_video_duration(file_path)
                
                self.history_logger.record_entry(
                    file_path=file_path,
                    video_duration_seconds=dur,
                    elapsed_seconds=elapsed,
                    device_name=self.transcriber.device_description,
                    model_name=self.transcriber.model_name,
                    status="BŁĄD",
                    error_message=str(e)
                )
                tqdm.write(f"❌ Error processing {filename}: {e}\n")
                failed_count += 1

        print("\n" + "=" * 50)
        print(f"🎉 Batch completed! Success: {successful_count}, Failed: {failed_count}")
        print(f"📜 Detailed history saved to: {os.path.abspath('history.txt')}")
        print("=" * 50)

    def _process_single_file(self, in_path: str) -> dict:
        """Internal pipeline for a single file."""
        filename = os.path.basename(in_path)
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

        return {
            "en_srt": en_srt,
            "pl_srt": pl_srt,
            "video": out_vid
        }