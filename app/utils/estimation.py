from moviepy import VideoFileClip
import os
import torch
from typing import List, Tuple

class TimeEstimator:
    """
    Estimates processing time based on actual video duration.
    """

    @staticmethod
    def get_video_duration(file_path: str) -> float:
        """
        Extracts duration of a video file in seconds.
        """
        try:
            with VideoFileClip(file_path) as clip:
                return float(clip.duration) if clip.duration is not None else 0.0
        except Exception:
            return 0.0

    @classmethod
    def get_total_duration(cls, file_paths: List[str]) -> float:
        """
        Calculates total video duration in seconds for a list of files.
        """
        total = 0.0
        for path in file_paths:
            total += cls.get_video_duration(path)
        return total

    @classmethod
    def estimate_processing_time(cls, total_duration_seconds: float) -> int:
        """
        Calculates estimated processing time in seconds.
        Factor: ~0.08x for GPU, ~0.8x for CPU.
        """
        speed_factor = 0.08 if torch.cuda.is_available() else 0.8
        estimated_total = total_duration_seconds * speed_factor
        return max(1, int(estimated_total))

    @classmethod
    def estimate_batch_time(cls, file_paths: List[str]) -> int:
        """
        Legacy helper: returns estimated processing time in seconds.
        """
        total_duration = cls.get_total_duration(file_paths)
        return cls.estimate_processing_time(total_duration)