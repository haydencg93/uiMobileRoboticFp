import pytest
from voice_control.microphone import AudioClip
from voice_control.push_to_talk import PushToTalk, process_utterance

class Mic:
    def __init__(self): self.starts = self.stops = self.cancels = 0
    def start(self): self.starts += 1
    def stop(self):
        self.stops += 1
        return AudioClip(b'\x01\x00',16000)
    def cancel(self): self.cancels += 1

class Recognizer:
    def __init__(self, text): self.text=text; self.calls=0
    def transcribe(self, clip): self.calls += 1; return self.text

def test_hold_release_repeat_keys_and_busy():
    m=Mic(); p=PushToTalk(m)
    assert p.press(); assert not p.press(); assert m.starts==1
    clip=p.release(); assert clip is not None and m.stops==1
    assert p.state=='processing'
    assert p.release() is None
    assert not p.press()  # Busy: discard, don't queue.
    r=Recognizer('move forward')
    outcome=process_utterance(clip,r)
    assert p.complete(outcome).command=='FORWARD'
    assert not p.press()  # Repeats of ignored held key don't start recording.
    assert p.release() is None
    assert p.press()
    assert r.calls==1

def test_cancel_during_recording_discard():
    m=Mic(); p=PushToTalk(m)
    p.press(); p.cancel()
    assert p.state=='idle' and m.cancels==1
    assert not p.press() # Still held until release.
    assert p.release() is None
    assert p.press()

def test_cancel_during_processing_discards_result():
    p=PushToTalk(Mic()); p.press(); clip=p.release(); p.cancel()
    assert p.state=='processing'
    assert p.complete(process_utterance(clip,Recognizer('stop'))) is None
    assert p.state=='idle'

@pytest.mark.parametrize('text,command', [('turn left','LEFT'),('stop','STOP'),('',None),('don’t move forward',None),('turn left and turn right',None)])
def test_one_outcome_per_utterance(text,command):
    r=Recognizer(text)
    out=process_utterance(AudioClip(b'\x01\x00',16000),r)
    assert out.transcript==text and out.command==command and r.calls==1
    assert out.recognition_ms>=0

def test_microphone_start_failure_leaves_idle(monkeypatch):
    m=Mic(); p=PushToTalk(m)
    def fail(): raise OSError('no mic')
    monkeypatch.setattr(m,'start',fail)
    with pytest.raises(OSError): p.press()
    assert p.state=='idle' and p.release() is None

def test_microphone_stop_failure_leaves_idle(monkeypatch):
    m=Mic(); p=PushToTalk(m); p.press()
    def fail(): raise OSError('no mic')
    monkeypatch.setattr(m,'stop',fail)
    with pytest.raises(OSError): p.release()
    assert p.state=='idle'

def test_recognizer_error_no_command_and_recovery():
    p=PushToTalk(Mic()); p.press(); clip=p.release()
    class Broken:
        def transcribe(self, clip): raise RuntimeError('recognizer failure')
    with pytest.raises(RuntimeError): process_utterance(clip,Broken())
    assert p.complete(None) is None
    assert p.press()

def test_duplicate_completion_ignored():
    p=PushToTalk(Mic()); p.press(); clip=p.release()
    result=process_utterance(clip,Recognizer('stop'))
    assert p.complete(result) is result
    assert p.complete(result) is None
