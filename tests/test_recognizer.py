import json
import pytest
from voice_control.microphone import AudioClip
from voice_control.recognizer import VoskRecognizer

class FakeDecoder:
    def __init__(self, segments, final):
        self.segments = iter(segments)
        self.final = final
        self.current = ''
        self.final_calls = 0
    def AcceptWaveform(self, chunk):
        self.current = next(self.segments, None)
        return self.current is not None
    def Result(self): return json.dumps({'text': self.current})
    def FinalResult(self):
        self.final_calls += 1
        return json.dumps({'text': self.final})
    def PartialResult(self): raise AssertionError('Partial results must never be read')

def test_combines_all_final_segments_in_order():
    decoder = FakeDecoder(['turn left', None], 'and turn right')
    recognizer = VoskRecognizer(model=object(), decoder_factory=lambda m,r: decoder, chunk_bytes=4)
    assert recognizer.transcribe(AudioClip(b'\x01\x00'*4, 16000)) == 'turn left and turn right'
    assert decoder.final_calls == 1

def test_fresh_decoder_per_utterance_and_correct_sample_rate():
    decoders = []
    def factory(model, rate):
        assert rate == 48000
        d = FakeDecoder([], 'stop'); decoders.append(d); return d
    recognizer = VoskRecognizer(model=object(), decoder_factory=factory)
    clip = AudioClip(b'\x01\x00'*4, 48000)
    assert recognizer.transcribe(clip) == recognizer.transcribe(clip) == 'stop'
    assert len(decoders) == 2

def test_digital_silence_does_not_invoke_decoder():
    def fail(*args): raise AssertionError('silence must not reach decoder')
    r = VoskRecognizer(model=object(), decoder_factory=fail)
    assert r.transcribe(AudioClip(b'\x00\x00'*100, 16000)) == ''

def test_empty_final_is_rejected_as_empty_transcript():
    r = VoskRecognizer(model=object(), decoder_factory=lambda m,r: FakeDecoder([], ''))
    assert r.transcribe(AudioClip(b'\x01\x00',16000)) == ''

def test_decoder_failure_is_not_swallowed():
    def fail(*args): raise RuntimeError('recognizer unavailable')
    r = VoskRecognizer(model=object(), decoder_factory=fail)
    with pytest.raises(RuntimeError): r.transcribe(AudioClip(b'\x01\x00',16000))

def test_missing_model_fails_without_import_or_download(tmp_path):
    with pytest.raises(FileNotFoundError): VoskRecognizer(model_path=tmp_path/'missing')
