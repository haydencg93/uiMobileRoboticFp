import pytest
from voice_control.microphone import Microphone, CaptureError, AudioClip

class Stream:
    def __init__(self, callback, **kwargs):
        self.callback = callback
        self.active = False
        self.closed = False
        self.kwargs = kwargs
    def start(self): self.active = True
    def stop(self): self.active = False
    def close(self): self.closed = True
    def feed(self, data, status=False):
        self.callback(data, len(data)//2, None, status)

class Backend:
    def query_devices(self, device, kind): return {'default_samplerate': 16000}
    def RawInputStream(self, **kwargs):
        self.stream = Stream(**kwargs)
        return self.stream

@pytest.fixture
def mic():
    backend = Backend()
    return Microphone(backend=backend, max_seconds=1), backend

def test_capture_mono_pcm_and_cleanup(mic):
    m, b = mic
    m.start()
    b.stream.feed(b'\x01\x00'*20)
    b.stream.feed(b'\x02\x00'*10)
    assert m.stop() == AudioClip(b'\x01\x00'*20+b'\x02\x00'*10, 16000)
    assert b.stream.closed
    assert b.stream.kwargs['channels'] == 1
    assert b.stream.kwargs['dtype'] == 'int16'

def test_cancel_discards_and_next_capture_is_fresh(mic):
    m,b = mic
    m.start(); b.stream.feed(b'\x01\x00'); m.cancel()
    assert b.stream.closed
    m.start(); b.stream.feed(b'\x02\x00')
    assert m.stop().pcm == b'\x02\x00'

@pytest.mark.parametrize('data,status', [(b'',False),(b'\x00\x00',True),(b'\x00\x00'*16001,False)])
def test_invalid_capture_is_rejected(mic,data,status):
    m,b = mic
    m.start(); b.stream.feed(data,status)
    with pytest.raises(CaptureError): m.stop()
    assert b.stream.closed

def test_double_start_rejected(mic):
    m,b = mic
    m.start()
    with pytest.raises(CaptureError): m.start()
    m.cancel()

def test_disconnected_stream_rejected(mic):
    m,b = mic
    m.start(); b.stream.feed(b'\x01\x00'); b.stream.active=False
    with pytest.raises(CaptureError): m.stop()
    assert b.stream.closed

def test_failed_start_closes_stream(mic, monkeypatch):
    m,b = mic
    def fail(self): raise OSError('device unavailable')
    monkeypatch.setattr(Stream, 'start', fail)
    with pytest.raises(CaptureError): m.start()
    assert b.stream.closed
