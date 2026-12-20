"""Voice Engine module for audio input/processing."""

import io
import logging
import os
import tempfile
from typing import Tuple, Optional

from utils import get_theme_color, THEMES, DEFAULT_THEME

logger = logging.getLogger(__name__)


class VoiceEngine:
    """Handles voice input transcription and processing."""

    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.client = None
        self._initialize_client()

    def _initialize_client(self) -> None:
        """Initialize the AI client for voice processing."""
        try:
            from google import genai
            if self.api_key:
                self.client = genai.Client(api_key=self.api_key)
                logger.info("Voice engine client initialized")
            else:
                logger.warning("No API key provided for voice engine")
        except ImportError:
            logger.warning("google-genai not available for voice processing")

    def transcribe_audio(self, audio_bytes: bytes) -> Tuple[Optional[str], Optional[str]]:
        """
        Transcribe audio bytes to text using Gemini AI.

        Returns:
            Tuple of (transcribed_text, error_message).
        """
        if not self.client:
            return None, "Voice processing client not available. Please check your API key."

        try:
            from google.genai import types

            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    "Transcribe this audio file into text. Return only the transcribed text.",
                    types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                ]
            )

            if not response or not response.text:
                return None, "Empty response from voice transcription API."

            transcribed_text = response.text.strip()
            logger.info(f"Audio transcribed: {len(transcribed_text)} characters")
            return transcribed_text, None

        except Exception as e:
            logger.error(f"Audio transcription failed: {e}")
            return None, f"Audio transcription error: {str(e)}"

    def validate_audio_file(self, audio_bytes: bytes) -> Tuple[bool, Optional[str]]:
        """
        Validate audio file format and size.

        Returns:
            Tuple of (is_valid, error_message).
        """
        if not audio_bytes:
            return False, "No audio data provided"

        max_size = 50 * 1024 * 1024  # 50 MB limit
        if len(audio_bytes) > max_size:
            return False, f"Audio file too large: {len(audio_bytes)} bytes (max {max_size} bytes)"

        # Check for valid audio magic numbers
        if audio_bytes[:4] == b'RIFF' and audio_bytes[8:12] == b'WAVE':
            return True, None
        elif audio_bytes[:4] == b'ID3' or audio_bytes[:3] == b'\xff\xfb':
            return True, None
        elif audio_bytes[:4] == b'OggS':
            return True, None
        elif audio_bytes[:4] == b'fLaC':
            return True, None
        else:
            # Try to process anyway - might still work
            return True, None

    def save_audio_to_temp(self, audio_bytes: bytes, extension: str = ".wav") -> Optional[str]:
        """
        Save audio bytes to a temporary file.

        Returns:
            Path to temp file or None on failure.
        """
        try:
            temp_dir = tempfile.mkdtemp(prefix="voice_")
            temp_path = os.path.join(temp_dir, f"audio{extension}")
            with open(temp_path, 'wb') as f:
                f.write(audio_bytes)
            return temp_path
        except Exception as e:
            logger.error(f"Failed to save audio: {e}")
            return None

    def cleanup_temp_file(self, filepath: str) -> None:
        """Clean up a temporary audio file."""
        try:
            if os.path.exists(filepath):
                os.unlink(filepath)
                dir_path = os.path.dirname(filepath)
                if os.path.exists(dir_path) and not os.listdir(dir_path):
                    os.rmdir(dir_path)
        except Exception as e:
            logger.warning(f"Failed to cleanup temp file {filepath}: {e}")


def get_voice_engine(api_key: str = None) -> VoiceEngine:
    """Get singleton voice engine instance."""
    global _voice_engine_instance
    if '_voice_engine_instance' not in globals() or api_key:
        _voice_engine_instance = VoiceEngine(api_key=api_key)
    return _voice_engine_instance