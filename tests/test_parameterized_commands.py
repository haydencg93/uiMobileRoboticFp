"""Experimental dry-run extension: written before implementation."""
import pytest
from voice_control.command_parser import parse_command
from voice_control.microphone import AudioClip
from voice_control.push_to_talk import PushToTalk, process_utterance


@pytest.mark.parametrize(('phrase', 'expected'), [
    ('move forward 0.5 meters', 'FORWARD:0.5'),
    ('move forward fifty centimeters', 'FORWARD:0.5'),
    ('move forward 50 centimeters', 'FORWARD:0.5'),
    ('move forward one meter', 'FORWARD:1'),
    ('move forward zero point two five meters', 'FORWARD:0.25'),
    ('move forward 0 point 5 meters', 'FORWARD:0.5'),
    ('move forward 0.05 meters', 'FORWARD:0.05'),
    ('move forward five centimeters', 'FORWARD:0.05'),
    ('move forward one hundred centimeters', 'FORWARD:1'),
    ('  TURN\tLEFT Forty-Five degrees! ', 'LEFT:45'),
    ('turn left 45 degrees', 'LEFT:45'),
    ('turn left one degree', 'LEFT:1'),
    ('turn right one hundred twenty degrees', 'RIGHT:120'),
    ('turn right one hundred and eighty degrees', 'RIGHT:180'),
    ('turn right 180 degrees', 'RIGHT:180'),
    ('turn ninety degrees left', 'LEFT:90'),
    ('turn 90 degrees right', 'RIGHT:90'),
    ('move forward', 'FORWARD'), ('turn left', 'LEFT'),
    ('turn right', 'RIGHT'), ('stop', 'STOP'),
])
def test_experimental_accepts(phrase, expected):
    assert parse_command(phrase, experimental_amounts=True) == expected


@pytest.mark.parametrize('phrase', [
    '', ' ', 'hello there', 'don’t move forward fifty centimeters',
    'do not turn left forty five degrees', 'turn left and turn right',
    'turn left 45 degrees and turn right 90 degrees',
    'move forward 0.5 meters then stop', 'please turn right 45 degrees',
    'move forward 50', 'move forward meters', 'turn left ninety',
    'move forward -0.5 meters', 'move forward negative five centimeters',
    'move forward 0 meters', 'move forward four centimeters',
    'move forward 1.01 meters', 'move forward two meters',
    'move forward 0.055 meters', 'move forward 5.5 centimeters',
    'move forward 1e-1 meters', 'move forward nan meters',
    'move forward half a meter', 'move forward 5 feet',
    'turn right 0 degrees', 'turn left -90 degrees',
    'turn right 181 degrees', 'turn right 360 degrees',
    'turn left 45.5 degrees', 'turn left ninety point five degrees',
    'turn left one two degrees', 'turn right one hundred hundred degrees',
    'turn left forty and five degrees', 'turn left forty--five degrees',
    'turn left one hundred and degrees', 'turn left ninety ninety degrees',
    'move forward zero point meters', 'move forward zero point twenty meters',
    'move forward 0.2.5 meters', 'stop 90 degrees', 'turn right 45 meters',
])
def test_experimental_rejects(phrase):
    assert parse_command(phrase, experimental_amounts=True) is None


@pytest.mark.parametrize('phrase', ['move forward one meter', 'turn right 90 degrees'])
def test_extension_is_opt_in(phrase):
    assert parse_command(phrase) is None


class FakeRecognizer:
    def __init__(self, phrase):
        self.phrase = phrase
        self.calls = 0

    def transcribe(self, clip):
        self.calls += 1
        return self.phrase


class FakeMicrophone:
    def start(self): pass
    def stop(self): return AudioClip(b'\x01\x00', 16000)
    def cancel(self): pass


@pytest.mark.parametrize(('phrase', 'enabled', 'expected'), [
    ('turn left forty five degrees', True, 'LEFT:45'),
    ('turn left forty five degrees', False, None),
    ('move forward fifty centimeters then stop', True, None),
    ('stop', True, 'STOP'),
])
def test_one_final_outcome(phrase, enabled, expected):
    ptt = PushToTalk(FakeMicrophone())
    recognizer = FakeRecognizer(phrase)
    assert ptt.press()
    clip = ptt.release()
    outcome = process_utterance(clip, recognizer, experimental_amounts=enabled)
    assert outcome.command == expected
    assert ptt.complete(outcome) is outcome
    assert ptt.complete(outcome) is None
    assert recognizer.calls == 1


def test_diagnostics_opt_in(monkeypatch, capsys):
    import sys
    from voice_control import diagnostics
    monkeypatch.setattr(diagnostics, 'VoskRecognizer', lambda _: FakeRecognizer('move forward one meter'))
    monkeypatch.setattr(diagnostics, 'read_wav', lambda _: AudioClip(b'\x01\x00', 16000))
    monkeypatch.setattr(sys, 'argv', ['diagnostics', 'transcribe', 'test.wav', '--experimental-amounts'])
    diagnostics.main()
    assert "Dry-run command: 'FORWARD:1'" in capsys.readouterr().out
