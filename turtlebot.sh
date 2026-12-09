#!/usr/bin/env bash
set -eu
robot=${ROBOT_SSH:-turtle@fe80::da3a:ddff:fecb:24e7%20}
app=${SPEECH_DIR:-/mnt/c/Users/zhanghwang/turtlebot-voice}
sshdir=/mnt/c/Windows/System32/OpenSSH
mode=${1:-preview}
case "$mode" in
save)
  cd "${ROBOT_REPO:-$HOME/uiMobileRoboticFp}"
  [[ $(git branch --show-current) == feat/motion-controller ]] || { echo 'Switch to feat/motion-controller first.'; exit 1; }
  git diff --cached --quiet || { echo 'Review your staged changes first.'; exit 1; }
  tmp=$(mktemp -d)
  trap 'rm -rf "$tmp"' EXIT
  cp "$app/speech_drive.py" "$tmp/"
  host=${robot#*@}
  [[ $host != *:* ]] || host="[$host]"
  "$sshdir/scp.exe" "${robot%@*}@$host:/home/turtle/voice_motion.py" "$(wslpath -w "$tmp/voice_motion.py")"
  python3 -m py_compile "$tmp/"*.py
  mkdir -p motion_control
  for f in speech_drive.py motion_control/voice_motion.py; do
    if [[ -e $f ]] && ! cmp -s "$f" "$tmp/${f##*/}"; then
      if ! git ls-files --error-unmatch "$f" >/dev/null 2>&1 || ! git diff --quiet -- "$f"; then
        echo "Review local edits to $f first."; exit 1
      fi
    fi
  done
  cp "$tmp/speech_drive.py" .
  cp "$tmp/voice_motion.py" motion_control/
  git add -- speech_drive.py motion_control/voice_motion.py
  git diff --cached --quiet || git commit -m "Save tested TurtleBot voice and motion scripts"
  git push -u origin feat/motion-controller
  exit ;;
preview|live) ;;
*) echo 'Usage: bash turtlebot.sh [preview|live|save]'; exit 2 ;;
esac
cd "$app"
[[ -f speech_drive.py && -f .venv/Scripts/python.exe ]] || { echo "Speech setup missing in $app"; exit 1; }
# SSH exits after odometry is ready. Detached bring-up survives the login.
"$sshdir/ssh.exe" "$robot" 'bash -s' <<'ROBOT'
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=3 TURTLEBOT3_MODEL=burger
[[ -f ~/voice_motion.py ]] || { echo "Missing ~/voice_motion.py"; exit 1; }
if pgrep -f '[p]ython3 .*voice_motion.py' >/dev/null; then
  echo "Close the existing voice controller first."; exit 1
fi
if ! timeout 5 ros2 topic echo /odom --once >/dev/null; then
  if ! pgrep -f '[r]os2 launch turtlebot3_bringup robot.launch.py' >/dev/null; then
    nohup ros2 launch turtlebot3_bringup robot.launch.py > ~/voice_bringup.log 2>&1 </dev/null &
  fi
  timeout 25 ros2 topic echo /odom --once >/dev/null || { echo "Odometry unavailable. Check ~/voice_bringup.log"; exit 1; }
fi
echo "Robot odometry ready."
ROBOT
args=()
[[ $mode != live ]] || args+=(--live)
exec ./.venv/Scripts/python.exe ./speech_drive.py "$robot" "${args[@]}"
