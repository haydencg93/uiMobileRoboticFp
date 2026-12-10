# Voice-controlled TurtleBot3 -- CS 3980 Mobile Robotics Final Project

Nomi Wang and Hayden Gamble
December 11, 2026

The laptop records speech with Vosk. WSL runs the launcher. Windows OpenSSH carries commands to the Pi, where ROS 2 Jazzy runs the motion controller. These instructions assume a course TurtleBot3 with the Jazzy bringup package and working sensors.

## Introduction
We built a system that lets a user tell a TurtleBot3 Burger to move forward, move backward, turn left, turn right, or stop. A laptop recognizes speech, and a ROS 2 Jazzy controller on the robot decides whether a requested movement can start and when it should end. We tested the controller with typed commands before connecting the microphone. In one forward trial, wheel odometry reported 0.301 m at a target of 0.30 m. An early obstacle test ended in a collision with a box. Comparing scans with the box present and removed led us to revise the stopping behavior. In a later live test, the revised controller stopped during a turn when it detected the Ethernet cable. These trials demonstrate the command and interruption behaviors. Hardware accuracy and reliability across repeated trials remain open questions.

## Setup Guide

### 1. Identify your robot (PowerShell)

Power on the robot and connect Ethernet. Use the Pi login and address supplied for your unit. For a link-local IPv6 address, append the Windows Ethernet interface index from this command:

```powershell
Get-NetIPInterface -AddressFamily IPv6
```

In `$env:USERPROFILE\.ssh\config`, add a block like the following. Replace the host and user with yours. The host can also be a reachable IPv4 address or hostname.

```sshconfig
Host coursebot
    HostName fe80::REPLACE_WITH_PI_ADDRESS%WINDOWS_ETHERNET_INDEX
    User turtle
    IdentityFile ~/.ssh/coursebot_demo
```

For a fresh laptop, create the .ssh directory first. Generate a dedicated key once (keep existing keys), upload its public half, and append it to your Pi account:

```powershell
New-Item -ItemType Directory -Force "$HOME\.ssh" | Out-Null
ssh-keygen -t ed25519 -f "$HOME\.ssh\coursebot_demo"
scp "$HOME\.ssh\coursebot_demo.pub" coursebot:coursebot_demo.pub
ssh coursebot 'umask 077 && mkdir -p ~/.ssh && echo >> ~/.ssh/authorized_keys && cat ~/coursebot_demo.pub >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys'
```

For a passphrase-protected key, run `Set-Service ssh-agent -StartupType Automatic` and `Start-Service ssh-agent` in administrator PowerShell, then `ssh-add "$HOME\.ssh\coursebot_demo"` in regular PowerShell. Verify `ssh -o BatchMode=yes coursebot hostname` prints your expected robot hostname without a prompt.

### 2. Get the project and prepare the microphone (PowerShell)

Install Git for Windows, Python 3.12, Windows OpenSSH Client and WSL with Bash. Clone the demo branch into a Windows folder accessible to WSL. For a fresh checkout:

```powershell
cd $HOME
git clone --branch feat/motion-controller https://github.com/haydencg93/uiMobileRoboticFp.git turtlebot-voice
cd turtlebot-voice
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[voice]"
.\.venv\Scripts\python.exe -m sounddevice
```

Choose the desired Windows default input device and enable microphone access for desktop apps. The model should contain `models\vosk-model-small-en-us-0.15\am\final.mdl`. If missing, run:

```powershell
New-Item -ItemType Directory -Force models | Out-Null
Invoke-WebRequest https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip -OutFile "$env:TEMP\vosk-en.zip"
Expand-Archive "$env:TEMP\vosk-en.zip" -DestinationPath models -Force
```

### 3. Install the controller and read the robot settings

From the Windows checkout, copy the controller for a fresh installation. On a previously edited Pi, back up or compare the existing file first.

```powershell
scp .\motion_control\voice_motion.py coursebot:voice_motion.py
ssh coursebot
```

In the interactive Pi shell:

```bash
source /opt/ros/jazzy/setup.bash
echo "domain=${ROS_DOMAIN_ID:-0} model=$TURTLEBOT3_MODEL lidar=$LDS_MODEL"
ros2 pkg prefix turtlebot3_bringup
ros2 topic list -t
```

Record the domain, base model and LiDAR model. If a model is blank, check the unit's lab configuration or hardware label. With bringup running, use the prefix shared by odom, imu, scan and cmd_vel: for `/turtle3/odom` enter `turtle3`; for `/odom` enter an empty string. If bringup is stopped, use the namespace assigned in the lab and confirm it in preview. Type `exit`.

### 4. Configure the launcher (WSL)

Open WSL and change to the Windows checkout (replace WINDOWS_USER). Set these variables in the same shell. Values below illustrate turtle3; populate them using step 3 for another unit.

```bash
cd /mnt/c/Users/WINDOWS_USER/turtlebot-voice
export ROBOT_SSH=coursebot
export ROS_DOMAIN_ID=3
export TURTLEBOT3_MODEL=burger
export LDS_MODEL=LDS-02
export ROBOT_NAMESPACE=turtle3
bash turtlebot.sh preview
```

For root topics use `export ROBOT_NAMESPACE=''`. The launcher defaults to the checkout containing the script. If your Git checkout and Windows microphone app are separate, set `SPEECH_DIR` to the app's WSL path and ensure its speech_drive.py is the updated version. Keep machine-specific exports in a local shell file if you want to source them again.

### 5. Run

Wait for **Robot odometry ready** and **READY PREVIEW**. Press Enter, wait for the recording prompt, say “turn left,” and press Enter again. Look for **LEFT** and **Starting LEFT**. Preview publishes to the test velocity topic. Type q and press Enter to exit. Clear the floor and Ethernet cable, then run `bash turtlebot.sh live` and wait for **READY LIVE**. Use s followed by Enter at the menu for a keyboard STOP. Commands support forward, backward, left, right and stop. Use q to end the session.

If startup reports unavailable odometry, check the namespace and domain against the Pi and inspect `~/voice_bringup.log` on the Pi. If preview reports stale sensors, check scan plus imu for turns or scan plus odom for translation. If recognition prints None, repeat the recording and verify the Windows input device.

### Save project edits

On feat/motion-controller, `bash turtlebot.sh save` retrieves the Pi controller and Windows speech script, syntax-checks, commits changes to those files and pushes. Use a separate Git commit for launcher or documentation edits. Check `git status --short --branch` before and after.
