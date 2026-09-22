import os
import logging
from datetime import datetime
from typing import Optional, List, Dict

class HistoryLogger:
    """
    Manages structured human-readable history (history.txt) 
    and detailed technical application logs (app.log).
    """

    def __init__(self, history_file: str = "history.txt", log_file: str = "app.log"):
        self.history_file = history_file
        self.log_file = log_file
        self._setup_technical_logger()

    def _setup_technical_logger(self):
        """Sets up python logging to app.log."""
        self.logger = logging.getLogger("SubtitleSuite")
        self.logger.setLevel(logging.INFO)

        # Avoid adding duplicate handlers if re-initialized
        if not self.logger.handlers:
            formatter = logging.Formatter(
                "[%(asctime)s] [%(levelname)s] %(message)s", 
                datefmt="%Y-%m-%d %H:%M:%S"
            )
            file_handler = logging.FileHandler(self.log_file, encoding="utf-8")
            file_handler.setFormatter(formatter)
            file_handler.setLevel(logging.INFO)
            self.logger.addHandler(file_handler)

    def log_info(self, message: str):
        self.logger.info(message)

    def log_error(self, message: str):
        self.logger.error(message)

    def log_warning(self, message: str):
        self.logger.warning(message)

    def record_entry(
        self,
        file_path: str,
        video_duration_seconds: float,
        elapsed_seconds: float,
        device_name: str,
        model_name: str,
        status: str,
        outputs: Optional[Dict[str, str]] = None,
        error_message: Optional[str] = None
    ) -> None:
        """
        Appends a formatted execution entry to history.txt and logs it.
        """
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        filename = os.path.basename(file_path)

        vid_min = int(video_duration_seconds // 60)
        vid_sec = int(video_duration_seconds % 60)
        dur_str = f"{vid_min} min {vid_sec} s"

        proc_min = int(elapsed_seconds // 60)
        proc_sec = int(elapsed_seconds % 60)
        proc_str = f"{proc_min} min {proc_sec} s ({elapsed_seconds:.1f}s)" if proc_min > 0 else f"{elapsed_seconds:.1f}s"

        lines = [
            "=" * 80,
            f"📅 Data: {now_str}",
            f"🎬 Plik: {filename}",
            f"📍 Ścieżka źródłowa: {os.path.abspath(file_path)}",
            f"⏱️ Długość wideo: {dur_str}",
            f"⚡ Czas przetwarzania: {proc_str}",
            f"🖥️ Sprzęt: {device_name} | Model: {model_name}",
            f"📌 Status: {status}",
        ]

        if error_message:
            lines.append(f"❌ Błąd: {error_message}")

        if outputs:
            lines.append("📂 Wyniki:")
            if "en_srt" in outputs:
                lines.append(f"   - Napisy EN: {outputs['en_srt']}")
            if "pl_srt" in outputs:
                lines.append(f"   - Napisy PL: {outputs['pl_srt']}")
            if "video" in outputs:
                lines.append(f"   - Wideo:     {outputs['video']}")

        lines.append("=" * 80 + "\n")
        entry_text = "\n".join(lines)

        # Write to history.txt
        try:
            with open(self.history_file, "a", encoding="utf-8") as f:
                f.write(entry_text)
        except Exception as e:
            self.logger.error(f"Failed to write to history file {self.history_file}: {e}")

        # Also log summary
        self.logger.info(f"Processed '{filename}': Status={status}, Duration={dur_str}, Elapsed={proc_str}")
