"""Hardware-independent key state machine and one-utterance processing."""
from dataclasses import dataclass
from time import perf_counter
from .command_parser import parse_command


@dataclass(frozen=True)
class Outcome:
    transcript: str
    command: str | None
    recognition_ms: float


def process_utterance(clip, recognizer, *, experimental_amounts=False):
    start = perf_counter()
    transcript = recognizer.transcribe(clip)
    return Outcome(transcript, parse_command(transcript, experimental_amounts=experimental_amounts), (perf_counter()-start)*1000)


class PushToTalk:
    """All state transitions run on the UI thread; recognition may run elsewhere."""
    def __init__(self, microphone):
        self.microphone = microphone
        self.state = 'idle'
        self.key_down = False
        self.discard_result = False

    def press(self):
        if self.key_down:
            return False
        self.key_down = True
        if self.state != 'idle':
            return False
        self.microphone.start()
        self.state = 'recording'
        return True

    def release(self):
        self.key_down = False
        if self.state != 'recording':
            return None
        self.state = 'idle'
        clip = self.microphone.stop()
        self.discard_result = False
        self.state = 'processing'
        return clip

    def complete(self, outcome):
        if self.state != 'processing':
            return None
        self.state = 'idle'
        return None if self.discard_result else outcome

    def cancel(self):
        if self.state == 'recording':
            self.state = 'idle'
            self.microphone.cancel()
        elif self.state == 'processing':
            self.discard_result = True
