# Voice-Controlled TurtleBot3

**University of Iowa · CS:3980 Mobile Robotics · Fall 2026**  
Nomi Wang and Hayden Gamble

We built a voice controller for a TurtleBot3 Burger. A laptop recognizes speech offline with Vosk and sends a command over SSH to the robot’s Raspberry Pi. A ROS 2 Jazzy node uses wheel odometry to measure distance, the IMU to track turns, and LiDAR to check for obstacles.

[Final report (PDF)](REPORT.pdf) · [Report source](REPORT.md) · [Demo setup](docs/DEMO.md)

## Voice commands

| Say | Target action |
| --- | --- |
| “Move forward” | Drive forward 0.30 m |
| “Move backward” | Reverse 0.30 m |
| “Turn left” | Rotate 90° left |
| “Turn right” | Rotate 90° right |
| “Stop” | Cancel the current movement and command zero velocity |

The controller stops early if LiDAR detects an object within 0.30 m, a required sensor stops reporting, or the movement lasts 10 seconds.

## Try it in preview

Follow the [setup guide](docs/DEMO.md) to configure the microphone, Vosk model, SSH connection, and robot. With ROS 2 bringup running, open PowerShell in the project folder. Replace `coursebot` with your robot’s SSH alias.

```powershell
.\.venv\Scripts\python.exe .\speech_drive.py coursebot
```

Wait for `READY PREVIEW`. Press **Enter**, say “move forward,” then press **Enter** again. Look for `FORWARD` in the terminal. Preview sends commands to `/test_cmd_vel`, so the wheels stay still. A timeout after 10 seconds is expected if the robot stays in place.

At the menu, type `s` and press **Enter** to stop, or `q` and press **Enter** to quit. For live motion, clear the floor and cables, then restart with `--live`.

## Team

- **Nomi Wang** developed the [ROS 2 motion controller](motion_control/voice_motion.py), sensor checks, and demo launcher.
- **Hayden Gamble** developed the [speech recognition pipeline](voice_control/), command parser, and [SSH bridge](speech_drive.py).
