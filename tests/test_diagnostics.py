import wave
import pytest
from voice_control.diagnostics import read_wav, write_wav
from voice_control.microphone import AudioClip

def test_wav_roundtrip(tmp_path):
    clip=AudioClip(b'\x01\x00'*8,48000)
    path=tmp_path/'test.wav'
    write_wav(path,clip)
    assert read_wav(path)==clip

def test_stereo_wav_rejected(tmp_path):
    path=tmp_path/'stereo.wav'
    with wave.open(str(path),'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(16000); f.writeframes(b'\x00'*8)
    with pytest.raises(ValueError): read_wav(path)
