import whisper
import torch
from typing import List, Dict, Any

class TranscriptionService:
    """
    Service responsible for converting speech to text using the Whisper model.
    Optimized for weak hardware by allowing CPU fallback.
    """

    def __init__(self, model_name: str = "base") -> None:
        """
        Initializes the model on the best available device.

        Args:
            model_name: The size/type of the Whisper model (base/small).
        """
        self._model_name = model_name
        self._device = "cuda" if torch.cuda.is_available() else "cpu"
        self._device_description = f"GPU ({torch.cuda.get_device_name(0)})" if self._device == "cuda" else "CPU"
        
        print(f"--- Loading Whisper model '{model_name}' on device: {self._device.upper()} ---")
        if self._device == "cuda":
            print(f"⚡ Using GPU: {torch.cuda.get_device_name(0)}")
        else:
            print("⚠️ No CUDA GPU detected, falling back to CPU.")

        # Load model into memory (automatically downloads on first run)
        self._model = whisper.load_model(model_name, device=self._device)

    @property
    def model_name(self) -> str:
        return self._model_name

    @property
    def device_description(self) -> str:
        return self._device_description

    def transcribe(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Transcribes the given file from English audio.

        Args:
            file_path: Path to the video or audio file.

        Returns:
            A list of transcribed segments.
        """
        # fp16=False is essential for CPU and older GPU stability
        result = self._model.transcribe(
            file_path, 
            language="en", 
            fp16=(self._device == "cuda")
        )
        return result.get("segments", [])