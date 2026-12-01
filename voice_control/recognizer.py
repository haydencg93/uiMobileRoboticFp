"""Offline Vosk adapter; one complete transcript per recorded utterance."""
import json
from pathlib import Path
from .microphone import AudioClip


class VoskRecognizer:
    def __init__(self, model_path=None, *, model=None, decoder_factory=None, chunk_bytes=8000):
        if chunk_bytes <= 0 or chunk_bytes % 2:
            raise ValueError('chunk_bytes must be a positive even number')
        if model is None:
            if model_path is None or not Path(model_path).is_dir():
                raise FileNotFoundError(f'Local Vosk model not found: {model_path}')
            from vosk import Model
            model = Model(str(Path(model_path).resolve()))
        if decoder_factory is None:
            from vosk import KaldiRecognizer
            decoder_factory = KaldiRecognizer
        self.model = model
        self.decoder_factory = decoder_factory
        self.chunk_bytes = chunk_bytes

    @staticmethod
    def _text(payload):
        text = json.loads(payload)['text']
        if not isinstance(text, str):
            raise ValueError('Invalid transcript from recognizer')
        return text.strip()

    def transcribe(self, clip: AudioClip) -> str:
        if not clip.pcm or not any(clip.pcm):
            return ''
        if len(clip.pcm) % 2 or clip.sample_rate <= 0:
            raise ValueError('Invalid PCM audio')
        decoder = self.decoder_factory(self.model, clip.sample_rate)
        parts = []
        for offset in range(0, len(clip.pcm), self.chunk_bytes):
            if decoder.AcceptWaveform(clip.pcm[offset:offset+self.chunk_bytes]):
                parts.append(self._text(decoder.Result()))
        parts.append(self._text(decoder.FinalResult()))
        # Intermediate finalized segments belong to the same push-to-talk utterance.
        return ' '.join(part for part in parts if part)
