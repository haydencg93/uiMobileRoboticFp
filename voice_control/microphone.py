"""Capture bounded, mono, signed 16-bit PCM from a local input device."""
from dataclasses import dataclass


class CaptureError(RuntimeError):
    pass


@dataclass(frozen=True)
class AudioClip:
    pcm: bytes
    sample_rate: int


class Microphone:
    def __init__(self, device=None, max_seconds=8, backend=None):
        if max_seconds <= 0:
            raise ValueError('max_seconds must be positive')
        if backend is None:
            import sounddevice as backend
        self.backend = backend
        self.device = device
        self.max_seconds = max_seconds
        self._stream = None
        self._chunks = []
        self._size = 0
        self._error = None

    def start(self):
        if self._stream is not None:
            raise CaptureError('Already recording')
        self._chunks, self._size, self._error = [], 0, None
        try:
            self.sample_rate = int(self.backend.query_devices(self.device, 'input')['default_samplerate'])
            self._limit = int(self.sample_rate * self.max_seconds * 2)
            self._stream = self.backend.RawInputStream(
                device=self.device, samplerate=self.sample_rate, channels=1,
                dtype='int16', callback=self._on_audio)
            self._stream.start()
        except Exception as exc:
            try:
                self.cancel()
            except Exception:
                pass
            raise CaptureError(f'Cannot start microphone: {exc}') from exc

    def _on_audio(self, data, frames, time_info, status):
        # PortAudio calls this on its own thread; do not do recognition here.
        if self._error:
            return
        if status:
            self._error = f'Audio device reported an error: {status}'
            return
        if self._size + len(data) > self._limit:
            self._error = 'Recording exceeded maximum duration'
            return
        self._chunks.append(bytes(data))
        self._size += len(data)

    def _close(self):
        stream, self._stream = self._stream, None
        if stream is not None:
            try:
                stream.stop()
            finally:
                stream.close()

    def stop(self):
        if self._stream is None:
            raise CaptureError('Not recording')
        try:
            active = self._stream.active
            self._close()  # Wait until callbacks finish before reading buffer.
            if not active:
                raise CaptureError('Microphone stopped unexpectedly')
            if self._error:
                raise CaptureError(self._error)
            pcm = b''.join(self._chunks)
            if not pcm or len(pcm) % 2:
                raise CaptureError('Empty or invalid recording')
            return AudioClip(pcm, self.sample_rate)
        except CaptureError:
            raise
        except Exception as exc:
            raise CaptureError(f'Cannot finish recording: {exc}') from exc
        finally:
            try:
                self._close()
            finally:
                self._chunks = []

    def cancel(self):
        try:
            self._close()
        finally:
            self._chunks, self._size, self._error = [], 0, None
