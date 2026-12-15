# Commands (Hayden's)

## Terminal 1 — robot bring-up

```bash
ssh "turtle@turtle6.local"
```

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=3 TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_bringup robot.launch.py
```

## Terminal 2 — robot checks

```bash
ssh "turtle@turtle6.local"
```

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=3
ros2 topic info -v /cmd_vel
ros2 topic echo /odom --once
```

## Terminal 2 — preview topic

```bash
ros2 topic echo /test_cmd_vel
```

## Terminal 2 — live topic

```bash
ros2 topic echo /cmd_vel
```

## Terminal 3 — PC app, preview

```powershell
cd C:\Users\hayde\Documents\GitHub\uiMobileRoboticFp
.venv\Scripts\python.exe speech_drive.py "turtle@turtle6.local"
```

## Terminal 3 — PC app, live

```powershell
.venv\Scripts\python.exe speech_drive.py "turtle@turtle6.local" --live
```

## Terminal 3 — app keys

```text
s
q
```

## Setup — one time, or when voice_motion.py changes

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[voice,dev]"
.venv\Scripts\python.exe -m pytest -q
scp motion_control/voice_motion.py "turtle@turtle6.local:/home/turtle/voice_motion.py"
```

## Setup — microphone check

```powershell
.venv\Scripts\python.exe -m voice_control.diagnostics capture check.wav --seconds 3
.venv\Scripts\python.exe -m voice_control.diagnostics transcribe check.wav
```
