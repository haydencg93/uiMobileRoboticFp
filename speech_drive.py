"""Place beside pyproject.toml in Hayden's repository on the microphone PC."""
import argparse
import subprocess
from pathlib import Path

from voice_control.command_parser import parse_command
from voice_control.microphone import Microphone
from voice_control.recognizer import VoskRecognizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("robot", help="SSH destination used by this PC")
    parser.add_argument("--model", default="models/vosk-model-small-en-us-0.15")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    recognizer = VoskRecognizer(Path(args.model))
    mic = Microphone()
    remote = "source /opt/ros/jazzy/setup.bash && export ROS_DOMAIN_ID=3 && exec python3 ~/voice_motion.py --stdin"
    if args.live:
        remote += " --live"
    with subprocess.Popen(["ssh", "-T", args.robot, "bash -c '" + remote + "'"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as robot:
        from threading import Thread

        print("Connecting to turtle3. Enter the Pi password if prompted.", flush=True)
        expected = "READY LIVE" if args.live else "READY PREVIEW"
        for line in robot.stdout:
            print(line, end="", flush=True)
            if line.strip() == expected:
                break
        else:
            raise SystemExit(f"SSH ended before the controller was ready (exit {robot.wait()}).")

        def show_robot_output():
            for line in robot.stdout:
                print(line, end="", flush=True)

        Thread(target=show_robot_output, daemon=True).start()

        try:
            while robot.poll() is None:
                action = input("Enter to record | s to stop | q to quit: ").strip().lower()
                if action == "q":
                    break
                if action == "s":
                    cmd = "STOP"
                elif action == "":
                    mic.start()
                    try:
                        input("Speak, then press Enter: ")
                    except BaseException:
                        mic.cancel()
                        raise
                    transcript = recognizer.transcribe(mic.stop())
                    phrase = " ".join(transcript.lower().split())
                    cmd = "BACKWARD" if phrase == "move backward" else parse_command(transcript)
                    print(f"Heard {transcript!r} -> {cmd!r}")
                else:
                    continue
                if cmd:
                    robot.stdin.write(cmd + "\n")
                    robot.stdin.flush()
        except (KeyboardInterrupt, EOFError, BrokenPipeError):
            pass
        finally:
            try:
                robot.stdin.close()
            except BrokenPipeError:
                pass


if __name__ == "__main__":
    main()
