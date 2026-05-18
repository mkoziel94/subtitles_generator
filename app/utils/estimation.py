from moviepy import VideoFileClip
import os
from typing import List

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
                return clip.duration
        except Exception:
            return 0.0

    @classmethod
    def estimate_batch_time(cls, file_paths: List[str]) -> int:
        """
        Calculates total estimated time for a list of files.
        
        Assumption for CPU (Whisper 'base'): 
        Processing takes ~0.8s for every 1.0s of video.
        """
        total_duration_seconds = 0
        for path in file_paths:
            total_duration_seconds += cls.get_video_duration(path)
            
        # 0.8 is the safety factor for CPU processing
        # Adjust to 1.2 if your CPU is older
        estimated_total = total_duration_seconds * 0.8
        return int(estimated_total)