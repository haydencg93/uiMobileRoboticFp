"""Optional independent microphone and recognition smoke tests (local WAV only)."""
import argparse
from time import sleep
import wave
from .microphone import AudioClip, Microphone
from .recognizer import VoskRecognizer
from .command_parser import parse_command


def write_wav(path, clip):
    with wave.open(str(path), 'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(clip.sample_rate)
        f.writeframes(clip.pcm)


def read_wav(path):
    with wave.open(str(path), 'rb') as f:
        if f.getnchannels() != 1 or f.getsampwidth() != 2 or f.getcomptype() != 'NONE':
            raise ValueError('Expected mono 16-bit uncompressed WAV')
        return AudioClip(f.readframes(f.getnframes()), f.getframerate())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest='mode', required=True)
    capture = subs.add_parser('capture')
    capture.add_argument('wav')
    capture.add_argument('--seconds', type=float, default=3)
    capture.add_argument('--device', type=int)
    transcribe = subs.add_parser('transcribe')
    transcribe.add_argument('wav')
    transcribe.add_argument('--model', default='models/vosk-model-small-en-us-0.15')
    transcribe.add_argument('--experimental-amounts', action='store_true')
    args = p.parse_args()
    if args.mode == 'capture':
        if not 0 < args.seconds <= 8:
            p.error('seconds must be greater than zero and at most 8')
        mic = Microphone(device=args.device, max_seconds=args.seconds+1)
        mic.start()
        try:
            print('Recording now. Speak the test phrase.', flush=True)
            sleep(args.seconds)
            clip = mic.stop()
        finally:
            mic.cancel()
        write_wav(args.wav, clip)
        print(f'Saved local recording: {args.wav} ({clip.sample_rate} Hz)')
    else:
        text = VoskRecognizer(args.model).transcribe(read_wav(args.wav))
        command = parse_command(text, experimental_amounts=args.experimental_amounts)
        print(f'Transcript: {text!r}\nDry-run command: {command!r}')


if __name__ == '__main__':
    main()
