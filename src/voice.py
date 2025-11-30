from __future__ import annotations
"""
Voice integration using ElevenLabs.
Handles text-to-speech and speech-to-text.
"""

import io
from typing import Optional, Generator
from elevenlabs import ElevenLabs
from elevenlabs.core import ApiError

from .config import config


class VoiceEngine:
    """ElevenLabs voice integration for TTS and STT."""

    def __init__(self):
        self.client = ElevenLabs(api_key=config.elevenlabs.api_key)
        self.voices = config.elevenlabs.voices
        self.model = config.elevenlabs.model

    def get_voice_id(self, advisor_id: str) -> str:
        """Get the voice ID for an advisor."""
        return self.voices.get(advisor_id, self.voices.get("stoic"))

    def text_to_speech(
        self,
        text: str,
        advisor_id: str,
        stream: bool = False
    ) -> bytes | Generator[bytes, None, None]:
        """Convert text to speech using the advisor's voice."""

        voice_id = self.get_voice_id(advisor_id)

        try:
            if stream:
                # Return streaming audio
                return self.client.text_to_speech.convert_as_stream(
                    voice_id=voice_id,
                    text=text,
                    model_id=self.model,
                    output_format="mp3_44100_128"
                )
            else:
                # Return complete audio
                audio = self.client.text_to_speech.convert(
                    voice_id=voice_id,
                    text=text,
                    model_id=self.model,
                    output_format="mp3_44100_128"
                )
                # Collect all chunks into bytes
                return b"".join(audio)

        except ApiError as e:
            print(f"ElevenLabs API error: {e}")
            raise

    def text_to_speech_file(
        self,
        text: str,
        advisor_id: str,
        output_path: str
    ) -> str:
        """Convert text to speech and save to file."""

        audio_bytes = self.text_to_speech(text, advisor_id, stream=False)

        with open(output_path, "wb") as f:
            f.write(audio_bytes)

        return output_path

    def speech_to_text(self, audio_bytes: bytes) -> str:
        """Convert speech to text using ElevenLabs Scribe."""

        try:
            # Create a file-like object from bytes
            audio_file = io.BytesIO(audio_bytes)
            audio_file.name = "audio.mp3"

            result = self.client.speech_to_text.convert(
                file=audio_file,
                model_id="scribe_v1"
            )

            return result.text

        except ApiError as e:
            print(f"ElevenLabs STT error: {e}")
            raise

    def list_available_voices(self) -> list[dict]:
        """List available voices from ElevenLabs."""
        try:
            response = self.client.voices.get_all()
            return [
                {
                    "voice_id": voice.voice_id,
                    "name": voice.name,
                    "category": voice.category,
                    "labels": voice.labels
                }
                for voice in response.voices
            ]
        except ApiError as e:
            print(f"Error listing voices: {e}")
            return []


# Singleton instance
_voice_engine: Optional[VoiceEngine] = None


def get_voice_engine() -> VoiceEngine:
    """Get the singleton voice engine instance."""
    global _voice_engine
    if _voice_engine is None:
        _voice_engine = VoiceEngine()
    return _voice_engine
