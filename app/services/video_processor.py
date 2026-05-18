import subprocess
import os

class VideoProcessor:
    """Handles FFmpeg operations to merge subtitles into video."""

    def embed_subtitles(self, video_path: str, en_srt: str, pl_srt: str, output_path: str) -> None:
        """
        Uses FFmpeg to add SRT files as selectable subtitle tracks.
        """
        # We use MKV container as it's most reliable for multiple subtitle tracks
        command = [
            'ffmpeg', '-i', video_path,
            '-i', en_srt,
            '-i', pl_srt,
            '-map', '0', '-map', '1', '-map', '2',
            '-c', 'copy', # Copy video/audio without re-encoding (fast!)
            '-metadata:s:s:0', 'language=eng', '-metadata:s:s:0', 'title=English',
            '-metadata:s:s:1', 'language=pol', '-metadata:s:s:1', 'title=Polish',
            '-y', output_path
        ]
        
        try:
            subprocess.run(command, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            print(f"FFmpeg Error: {e.stderr.decode()}")