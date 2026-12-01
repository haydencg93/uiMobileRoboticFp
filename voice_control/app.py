"""Focused Windows push-to-talk window. DRY RUN ONLY: no ROS or SSH."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tkinter as tk
from .microphone import Microphone
from .recognizer import VoskRecognizer
from .push_to_talk import PushToTalk, process_utterance


class VoiceWindow:
    def __init__(self, root, microphone, recognizer, *, experimental_amounts=False):
        self.root = root
        self.recognizer = recognizer
        self.experimental_amounts = experimental_amounts
        self.ptt = PushToTalk(microphone)
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.future = None
        self.timeout = None
        root.title('TurtleBot voice control — experimental amounts (dry run)'
                   if experimental_amounts else 'TurtleBot voice control — dry run')
        root.geometry('600x300')
        self.status = tk.StringVar(value='Ready. Click this window, then hold SPACE.')
        self.details = tk.StringVar(value='No robot connection. Commands are only displayed.')
        tk.Label(root, text='Offline voice control', font=('Segoe UI', 19, 'bold')).pack(pady=18)
        tk.Label(root, text='Hold SPACE • speak • release SPACE\nESC cancels the current utterance (not a robot stop).').pack(pady=8)
        tk.Label(root, textvariable=self.status, font=('Segoe UI', 12, 'bold'), wraplength=560).pack(pady=10)
        tk.Label(root, textvariable=self.details, wraplength=560, justify='left').pack(pady=8)
        root.bind('<KeyPress-space>', self.press)
        root.bind('<KeyRelease-space>', self.release)
        root.bind('<Escape>', self.cancel)
        root.bind('<FocusOut>', self.cancel)
        root.protocol('WM_DELETE_WINDOW', self.close)

    def clear_timeout(self):
        if self.timeout is not None:
            self.root.after_cancel(self.timeout)
            self.timeout = None

    def press(self, event=None):
        try:
            if self.ptt.press():
                self.status.set('Recording… speak now')
                self.details.set('Release SPACE to finish.')
                self.timeout = self.root.after(int(self.ptt.microphone.max_seconds*1000), self.expire)
        except Exception as exc:
            self.status.set('Recording failed — no command')
            self.details.set(str(exc))
        return 'break'

    def expire(self):
        self.timeout = None
        self.cancel()
        self.status.set('Recording timed out — no command. Release SPACE.')

    def release(self, event=None):
        self.clear_timeout()
        try:
            clip = self.ptt.release()
            if clip is not None:
                self.status.set('Recognizing offline…')
                self.future = self.executor.submit(
                    process_utterance, clip, self.recognizer,
                    experimental_amounts=self.experimental_amounts)
                self.root.after(20, self.poll)
        except Exception as exc:
            self.ptt.complete(None)
            self.status.set('Recording failed — no command')
            self.details.set(str(exc))
        return 'break'

    def poll(self):
        if not self.future.done():
            self.root.after(20, self.poll)
            return
        try:
            result = self.ptt.complete(self.future.result())
            if result is None:
                self.status.set('Canceled — no command')
                self.details.set('Ready for a new utterance.')
            else:
                self.status.set(f'DRY RUN: {result.command}' if result.command else 'Rejected — no command')
                self.details.set(f'Transcript: {result.transcript!r}\nRecognition + parsing: {result.recognition_ms:.1f} ms')
                print(f'transcript={result.transcript!r} command={result.command!r} recognition_ms={result.recognition_ms:.1f}', flush=True)
        except Exception as exc:
            self.ptt.complete(None)
            self.status.set('Recognition failed — no command')
            self.details.set(str(exc))
        finally:
            self.future = None

    def cancel(self, event=None):
        self.clear_timeout()
        if self.ptt.state != 'idle':
            try:
                self.ptt.cancel()
                self.status.set('Canceled — no command')
                self.details.set('Release SPACE before trying again.')
            except Exception as exc:
                self.status.set('Capture cleanup failed — no command')
                self.details.set(str(exc))
        return 'break'

    def close(self):
        self.cancel()
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', default='models/vosk-model-small-en-us-0.15')
    parser.add_argument('--device', type=int, default=None)
    parser.add_argument('--list-devices', action='store_true')
    parser.add_argument('--experimental-amounts', action='store_true',
                        help='Preview proposed distance and turn angle commands; no robot connection')
    args = parser.parse_args()
    if args.list_devices:
        import sounddevice as sd
        print(sd.query_devices())
        return
    recognizer = VoskRecognizer(Path(args.model))
    microphone = Microphone(device=args.device)
    root = tk.Tk()
    VoiceWindow(root, microphone, recognizer, experimental_amounts=args.experimental_amounts)
    root.mainloop()


if __name__ == '__main__':
    main()
