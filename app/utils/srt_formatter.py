import datetime
from typing import List, Dict, Any

class SRTFormatter:
    """
    Handles the conversion of raw transcription data into the standard SRT format.
    """

    @staticmethod
    def format_timestamp(seconds: float) -> str:
        """
        Converts seconds into SRT timestamp format: HH:MM:SS,mmm.

        Args:
            seconds: The time in seconds.

        Returns:
            A string representation of the timestamp.
        """
        tdelta = datetime.timedelta(seconds=seconds)
        total_seconds = int(tdelta.total_seconds())
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        secs = total_seconds % 60
        millis = int(tdelta.microseconds / 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def segments_to_srt(self, segments: List[Dict[str, Any]]) -> str:
        """
        Constructs the content of an SRT file from a list of segments.

        Args:
            segments: A list of dictionaries containing 'start', 'end', and 'text'.

        Returns:
            A string containing the full SRT data.
        """
        output = []
        for i, seg in enumerate(segments, start=1):
            start = self.format_timestamp(seg['start'])
            end = self.format_timestamp(seg['end'])
            text = seg['text'].strip()
            output.append(f"{i}\n{start} --> {end}\n{text}\n")
        return "\n".join(output)