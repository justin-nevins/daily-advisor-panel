from __future__ import annotations
"""
Voice integration using ElevenLabs.
Handles text-to-speech and speech-to-text.
"""

import io
from typing import Optional, Generator

from .config import config

# Lazy import for Python 3.14 compatibility
ELEVENLABS_AVAILABLE = False
ELEVENLABS_ERROR = None

try:
    from elevenlabs.client import ElevenLabs
    from elevenlabs.core import ApiError
    ELEVENLABS_AVAILABLE = True
except Exception as e:
    ELEVENLABS_ERROR = str(e)
    ElevenLabs = None
    ApiError = Exception


class VoiceEngine:
    """ElevenLabs voice integration for TTS and STT."""

    def __init__(self):
        if not ELEVENLABS_AVAILABLE:
            raise RuntimeError(f"ElevenLabs not available: {ELEVENLABS_ERROR}")
        self.client = ElevenLabs(api_key=config.elevenlabs.api_key)
        self.voices = config.elevenlabs.voices
        self.model = config.elevenlabs.model

    def get_voice_id(self, advisor_id: str) -> str:
        return self.voices.get(advisor_id, self.voices.get("philosopher"))

    def text_to_speech(self, text: str, advisor_id: str, stream: bool = False):
        voice_id = self.get_voice_id(advisor_id)
        try:
            if stream:
                return self.client.text_to_speech.convert_as_stream(
                    voice_id=voice_id, text=text, model_id=self.model, output_format="mp3_44100_128")
            else:
                audio = self.client.text_to_speech.convert(
                    voice_id=voice_id, text=text, model_id=self.model, output_format="mp3_44100_128")
                return b"".join(audio)
        except ApiError as e:
            print(f"ElevenLabs API error: {e}")
            raise

    def text_to_speech_file(self, text: str, advisor_id: str, output_path: str) -> str:
        audio_bytes = self.text_to_speech(text, advisor_id, stream=False)
        with open(output_path, "wb") as f:
            f.write(audio_bytes)
        return output_path

    def speech_to_text(self, audio_bytes: bytes) -> str:
        try:
            audio_file = io.BytesIO(audio_bytes)
            audio_file.name = "audio.mp3"
            result = self.client.speech_to_text.convert(file=audio_file, model_id="scribe_v1")
            return result.text
        except ApiError as e:
            print(f"ElevenLabs STT error: {e}")
            raise

    def list_available_voices(self) -> list[dict]:
        try:
            response = self.client.voices.get_all()
            return [{"voice_id": v.voice_id, "name": v.name, "category": v.category, "labels": v.labels} for v in response.voices]
        except ApiError as e:
            print(f"Error listing voices: {e}")
            return []


class DummyVoiceEngine:
    """Stub voice engine when ElevenLabs is not available."""
    def text_to_speech(self, text: str, advisor_id: str, stream: bool = False):
        raise RuntimeError(f"Voice not available: {ELEVENLABS_ERROR}")
    def text_to_speech_file(self, text: str, advisor_id: str, output_path: str):
        raise RuntimeError(f"Voice not available: {ELEVENLABS_ERROR}")
    def speech_to_text(self, audio_bytes: bytes):
        raise RuntimeError(f"Voice not available: {ELEVENLABS_ERROR}")


_voice_engine = None

def get_voice_engine():
    global _voice_engine
    if _voice_engine is None:
        if ELEVENLABS_AVAILABLE:
            _voice_engine = VoiceEngine()
        else:
            _voice_engine = DummyVoiceEngine()
    return _voice_engine
