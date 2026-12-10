"""Place beside pyproject.toml in Hayden's repository on the microphone PC."""
import argparse
import shlex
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
    parser.add_argument("--domain", type=int, default=3)
    parser.add_argument("--namespace", default="/")
    args = parser.parse_args()
    recognizer = VoskRecognizer(Path(args.model))
    mic = Microphone()
    flags = ["--stdin"]
    if args.live:
        flags.append("--live")
    namespace = args.namespace.strip("/")
    if namespace:
        flags.append("--ros-args")
        for topic in ("odom", "imu", "scan", "cmd_vel", "test_cmd_vel"):
            flags.extend(["-r", f"/{topic}:=/{namespace}/{topic}"])
    remote = (f"source /opt/ros/jazzy/setup.bash && export ROS_DOMAIN_ID={args.domain} "
              f"&& exec python3 ~/voice_motion.py {shlex.join(flags)}")
    with subprocess.Popen(["ssh", "-T", args.robot, "bash -c " + shlex.quote(remote)],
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

