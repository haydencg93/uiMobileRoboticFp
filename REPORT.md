# Voice-Controlled TurtleBot3: The Complete System

**Final Project Report**

**CS 3980 Mobile Robotics**

Nomi Wang and Hayden Gamble

December 14, 2026

---

## 1. Introduction

### 1.1 The problem

A person who drives a mobile robot usually uses a keyboard, a joystick, or a tablet. Each of these needs a free hand and a screen. In a lab, a workshop, or a care setting, the operator often needs both hands for the task and still needs to move the robot. Speech is a natural control channel in that situation. It needs no extra device, and it keeps the operator's eyes on the robot.

Voice control is not a solved problem in practice. A recognizer can mishear a word, hear a similar word, or hear speech from another person. A wrong command moves a real robot with real obstacles. The interesting question is therefore not only "can the robot hear me?" but "what does the robot do when it hears the wrong thing, hears nothing, or loses a sensor?"

That question matters more as robots leave the lab. A fixed phrase set is easy to demonstrate and hard to make safe. The safety behavior, not the recognition demo, is the useful result.

### 1.2 What we built

The project lets a person move a TurtleBot3 Burger with speech. The user says one of five phrases: "move forward", "move backward", "turn left", "turn right", or "stop". The robot moves a short, fixed distance or angle, or it stops.

The system has two parts: the laptop that does speech recognition and the robot that does the sensor checks and the motion. This report explains both parts, then the link between them, the safety rules, and the evidence from tests and hardware trials.

A live forward trial reached 0.301 m at a target of 0.30 m. A later live turn stopped when the LiDAR saw the Ethernet cable. All five commands ran live at the final demo. The code has 117 passing automated tests. In an informal speech check, about one in three utterances produced the correct transcript, and every correct transcript produced the correct motion. Repeatability and end-to-end delay are not yet measured.

### 1.3 Why we chose this project

We chose voice control for three reasons:

1. We already knew TurtleBot3, the LiDAR, the wheel odometry, the IMU, and keyboard driving, because earlier labs used the same hardware. We could start from working hardware instead of learning a new robot.
2. The work divided into two clean halves: Hayden worked on speech capture and parsing, and Nomi worked on the ROS 2 controller and the motion. The two halves meet at one small interface: one command word.
3. A fixed vocabulary makes errors countable. With only five phrases, every run has one of a small number of outcomes: the correct action, a wrong action, or no action. That makes the project testable within one term.

### 1.4 Scope and evidence standard

The report separates three kinds of statements:

- **Design values**: 0.05 m/s, 0.30 m, 90°, and a 10-second deadline. These are settings in the code, not measurements.
- **Code behavior**: the parser rules and the stop conditions. These are visible in the code and in the automated tests.
- **Hardware observations**: a 0.301 m odometry result, a LiDAR stop on a cable, and a live demo of all five commands. These happened at least once but do not prove repeatability.

### 1.5 Division of work

Hayden Gamble built the voice side: audio capture, the Vosk adapter, the exact phrase parser, the push-to-talk state machine, the dry-run window, the diagnostic tool, and the SSH bridge.

Nomi Wang designed and implemented the ROS 2 motion controller for the course-provided TurtleBot3. The controller validates commands, tracks displacement and rotation using wheel odometry and IMU data, and stops the robot when LiDAR detects a nearby obstacle, sensor data becomes stale, or a movement times out. Nomi also developed the command listener, configurable demo, and launch script.

## 2. Related Work

Voice control of a mobile robot is a well-tried idea. The common pattern is the same in every source we read: capture speech, match it to a small set of command words, and turn each word into a velocity command for the base. The sources differ in where recognition runs, how they match the words, and how much navigation they add.

### 2.1 Cloud recognition on a TurtleBot3

Kasno et al. [5] control a TurtleBot3 Waffle-Pi with ROS Noetic. They record audio with a microphone, filter it, and send it to Google's speech recognition API through Python's `SpeechRecognition` library. They raise the recognizer's energy threshold to reject background noise, and they report recognition accuracy, response time, and navigation precision. Their result supports the idea that a small movement vocabulary works well. Two limits matter for us. The recognizer needs an internet connection and a cloud service. Also, the reported accuracy belongs to their room, their microphone, and their speakers.

### 2.2 Keyword matching without a cloud

Iyer [6] describes a three-part student project that drives a TurtleBot with voice and hand gestures. The voice part uses PyAudio and PocketSphinx, an offline recognizer, and matches the transcript against a dictionary of movement keywords. Offline recognition removes the network dependency. Keyword matching has a known weakness: a sentence that contains a keyword can trigger the action. "Don't move forward" contains "forward". We used that example as a rejection test.

### 2.3 A split ROS 2 design

The `Voice_controlled_turtlebot` repository [7] is the closest match to the shape of our software. It is a ROS 2 project that separates the microphone listener, the command parser, and the movement controller into different nodes. The split lets the developer test the controller with typed commands while the speech side is still changing. Our design does the same, with one difference: our speech side stays on a laptop outside ROS 2 and the command crosses the link as one line of text over SSH.

### 2.4 Voice plus full navigation

Inamdar et al. [8] combine voice input with ROS 2 Navigation2, LiDAR, and a camera, and they evaluate the system on five map configurations. This is the natural next step after bounded moves: the robot plans a route instead of driving a fixed distance. A full navigation stack also adds error sources, because a failed run can come from recognition, mapping, planning, or control. For a first evaluation, we kept the motion bounded, so a wrong result points to one part of the system.

### 2.5 What this project adds

Our project takes the common structure and makes three specific choices. First, recognition is offline, so the demo needs no network. Second, the accepted language is five exact phrases, and everything else is rejected. Third, every motion passes a sensor gate and has a hard stop: LiDAR clearance, sensor freshness, a 10-second deadline, and a STOP that is never ignored. The sources above describe working systems. They report less about what the robot does when the phrase is wrong or a sensor is stale. That failure behavior is the part we tried to test and report.

### 2.6 Sources

[1] Alpha Cephei. "Vosk Speech Recognition Toolkit." https://alphacephei.com/vosk/

[2] Open Robotics. "ROS 2 Jazzy Jalisco Documentation." https://docs.ros.org/en/jazzy/

[3] ROBOTIS. "TurtleBot3 e-Manual." https://emanual.robotis.com/docs/en/platform/turtlebot3/overview/

[4] M. Geier. "python-sounddevice Documentation." https://python-sounddevice.readthedocs.io/

[5] M. A. Kasno, N. M. Yatim, T.-W. Kang, J. M. Hee, J. Nam, and J.-W. Jung. "Voice-Controlled Navigation for TurtleBot3 using ROS Noetic and Speech Recognition." In 2024 15th International Conference on Information and Communication Technology Convergence (ICTC), Jeju Island, Korea, 2024, pp. 1970-1971. doi: 10.1109/ICTC62082.2024.10826802.

[6] R. Iyer. "TurtleBot Voice & Gesture Control," Parts 1-3. Medium. https://medium.com/cse-468-568-robotic-algorithms/turtlebot-voice-gesture-control-772095648962

[7] A. Konda. "Voice_controlled_turtlebot." GitHub. https://github.com/Adityakonda1/Voice_controlled_turtlebot

[8] R. R. Inamdar, S. Kavin Sundarr, K. B. Ajeyprasaath, and K. Kumba. "Voice Control Integrated Navigation System for Autonomous Robots." In Artificial Intelligence: Theory and Applications (AITA 2024), Lecture Notes in Networks and Systems, vol. 5588. Springer, Singapore, 2025. https://doi.org/10.1007/978-981-96-1918-4_31

## 3. Approach

### 3.1 System overview

**Table 1**: The five spoken phrases and their live effect.

| Spoken phrase | Command word | Live effect |
|---|---|---|
| "move forward" | FORWARD | Drive forward at 0.05 m/s until the robot has moved 0.30 m |
| "move backward" | BACKWARD | Drive backward at 0.05 m/s until the robot has moved 0.30 m |
| "turn left" | LEFT | Turn left at 0.30 rad/s until the robot has turned 90° |
| "turn right" | RIGHT | Turn right at 0.30 rad/s until the robot has turned 90° |
| "stop" | STOP | Publish zero velocity immediately |

The system uses a Windows laptop and the robot's Raspberry Pi.

- The laptop records the voice, turns it into text, checks the text against the allowed phrases, and sends one short command word over SSH. It does not run ROS 2, and it does not join the robot's ROS 2 network.
- The Pi runs ROS 2 Jazzy. A Python node receives the command word, checks the sensors, and publishes velocity commands to the robot base.

**Figure 1**: The data path, from the microphone to the wheel motors.

![The data path, from the microphone to the wheel motors.](mobileRobotics.drawio.png)

The split gives three practical benefits:

1. The microphone and the offline speech model stay on the laptop, where the operator can see the screen and hear the prompts.
2. The sensor checks and the motor commands stay on the robot, close to the hardware and the ROS 2 graph.
3. Only short text crosses the network. The laptop needs no ROS 2 install and no DDS configuration.

### 3.2 Preview and live modes

**Table 2**: The two modes.

| Mode | Topic | Base reacts? | What it proves |
|---|---|---|---|
| Preview | `/test_cmd_vel` | No | Voice capture, parsing, SSH, command validation, sensor gate, and velocity generation |
| Live | `/cmd_vel` | Yes | The same path plus real wheel motion and odometry feedback |

Preview is the default and the safe rehearsal mode. The base does not subscribe to `/test_cmd_vel`, so the wheels cannot turn. Live mode is opt-in and needs the explicit `--live` flag.

### 3.3 Voice recognition

*Author: Hayden Gamble.*

The voice side is a small, offline pipeline. It captures one utterance, transcribes it, and accepts only an exact allowed phrase. It does not stream audio to a cloud service, and it does not listen all the time.

**Audio capture**: the code is in `voice_control/microphone.py`. The class `Microphone` wraps the `sounddevice` library [4] and a PortAudio input stream.

- The stream is mono, signed 16-bit PCM. The code sets `channels=1` and `dtype='int16'`.
- The sample rate comes from the input device's default rate. On the demo PC, the default microphone reported 44,100 Hz. The code does not hard-code 16 kHz.
- The default maximum utterance is 8 seconds. The class counts bytes in the audio callback and raises an error if the limit is exceeded.
- The audio callback only copies bytes into a list. It does no recognition and no blocking work. This matters because PortAudio calls the callback on its own thread.
- `start()` opens and starts the stream. `stop()` closes the stream, waits for the callbacks to finish, checks for errors, and returns an `AudioClip` with the PCM bytes and the sample rate. `cancel()` throws the audio away.

The class raises a `CaptureError` in these cases:

- The microphone is already recording.
- The device cannot be opened.
- The device reports an error during capture.
- The recording is longer than the maximum.
- The stream stopped before the user finished.
- The recording is empty, or the byte count is odd.

Push-to-talk is a deliberate choice. The system records only when the operator asks. This avoids false activations from background speech, and it gives the operator a clear moment to speak.

**Speech-to-text with Vosk**: the recognizer is in `voice_control/recognizer.py`. It uses Vosk [1] with the local model `vosk-model-small-en-us-0.15`.

- The model is a local folder on the laptop. It is not downloaded at run time, and the code needs no internet access.
- A new `KaldiRecognizer` is created for each utterance. One utterance cannot leak state into the next one.
- The decoder is created with the clip's actual sample rate, not a fixed rate.
- The PCM is fed in 8,000-byte chunks. When Vosk finalizes a segment, the code reads `Result()` and keeps the text. At the end, it reads `FinalResult()` and joins the non-empty parts with spaces.
- The code reads only final results, not partial results. The transcript is therefore stable and complete before parsing.
- Digital silence is detected before the decoder is called. An all-zero clip returns an empty string.

The output is one plain-text transcript for the whole utterance, for example `move forward`. The small model does not add punctuation in normal use. The parser still tolerates some trailing punctuation.

**The exact phrase parser** is in `voice_control/command_parser.py` and is intentionally strict.

1. It converts the transcript to lower case.
2. It collapses all whitespace, including tabs, into single spaces.
3. It removes trailing `.`, `,`, `!`, `?`, `;`, and `:` characters.
4. It looks up the result in a fixed table.

**Table 3**: The phrases in the parser table.

| Accepted phrase | Command |
|---|---|
| move forward | FORWARD |
| turn left | LEFT |
| turn right | RIGHT |
| stop | STOP |

Every other phrase returns `None`. The tests show the intended rejects:

- `don't move forward` — a negation must not become a forward command.
- `turn left and turn right` — one utterance must not become two commands.
- `please move forward` — extra words are not ignored.
- `move forward now` — extra words are not ignored.
- `turn. left` — internal punctuation is not repaired.
- `forward and stop moving` — the phrase must be complete.
- Empty text and punctuation-only text.

This strictness is a safety choice. A wrong movement is worse than no movement. If the recognizer hears something outside the table, the parser returns `None`, the laptop sends nothing, and the operator can try again.

There is one special case in the bridge: `speech_drive.py` checks for the exact phrase `move backward` before it calls the parser, and maps it to `BACKWARD`. The parser itself has four commands, not five. The consequences are:

- The command-line demo supports backward.
- The dry-run window does not produce `BACKWARD`, because it calls the parser directly.
- A transcript with a trailing period, such as `move backward.`, does not match the bridge's exact check and is rejected, because the parser also has no backward entry. In practice the small Vosk model usually returns no punctuation.

**User interfaces and the diagnostic tool**: Table 4 shows the three ways to use the voice code.

**Table 4**: The three ways to use the voice code.

| Program | Purpose | Robot connection |
|---|---|---|
| `speech_drive.py` | The demo. Enter starts a recording, Enter stops it, the transcript is parsed, and the command is sent over SSH. | Yes, over SSH |
| `voice_control/app.py` | A Tkinter dry-run window. Hold Space to record, release to recognize. Shows the transcript and the command. | No. It only displays commands. |
| `voice_control/diagnostics.py` | Capture a WAV file and transcribe it later. Used to check the microphone and the model. | No |

The dry-run window also has an optional `--experimental-amounts` mode. This is a local prototype for phrases such as "move forward fifty centimeters". It is not part of the demo. It sends no ROS messages, and the robot controller does not parse amounts. The main parser rejects amounts unless the experimental flag is on. This keeps the demo to five fixed actions.

**Timing and failure behavior**: the window measures `recognition_ms` for transcription and parsing. The command-line demo does not print this value. That number is not the delay from the end of speech to the first wheel motion. The full delay also includes microphone stop, SSH transfer, the controller's 0.5-second stale check, and the next 20 Hz control tick. The full delay was not measured.

Failure behavior is conservative.

- No microphone or a missing model: the program reports an error and sends no command.
- Silence: the transcript is empty and the parser returns `None`.
- Unclear speech: the transcript is rejected unless it matches an allowed phrase.
- A clip longer than 8 seconds: `stop()` raises a capture error. In the command-line demo this ends the session. The SSH connection closes and the controller stops. This is fail-safe, but abrupt.

The operator sees a line like this for every accepted or rejected utterance:

```text
Heard 'move forward' -> 'FORWARD'
```

That line is the audit trail. If the command is `None`, nothing is sent.

### 3.4 The laptop-to-robot link

The bridge is in `speech_drive.py`. It uses the Windows OpenSSH client and the robot's normal Linux login.

**The SSH command** is built like this:

```text
ssh -T <robot> bash -c "source /opt/ros/jazzy/setup.bash && export ROS_DOMAIN_ID=3 && exec python3 ~/voice_motion.py --stdin [--live]"
```

Several details matter.

- `-T` disables pseudo-terminal allocation. Standard input and standard output become plain pipes. Command words travel on stdin, and the controller's output travels on stdout.
- The password prompt still uses the console, not the pipe. The user types the robot password once when SSH asks.
- `exec` replaces the remote shell with Python. The controller receives EOF and signals directly, without an extra shell process.
- `--stdin` tells the controller to read command words from standard input.
- `--live` selects `/cmd_vel`. Without it, the controller publishes to `/test_cmd_vel`.
- `--domain` defaults to 3. It sets `ROS_DOMAIN_ID` on the robot. The bring-up must use the same domain.
- `--namespace` adds ROS remapping rules for `/odom`, `/imu`, `/scan`, `/cmd_vel`, and `/test_cmd_vel`. For example, a robot with topics under `/turtle6/` can be used with `--namespace turtle6`.

**Startup handshake**: the controller prints one of two lines:

```text
READY PREVIEW
READY LIVE
```

The laptop waits for the exact line before it shows the menu. If SSH ends before that line, the program exits with an error instead of pretending the robot is ready. This check stops the operator from typing commands into a dead session.

**The session loop**: after startup, the laptop does this.

1. Print `Enter to record | s to stop | q to quit:`.
2. On Enter, start the microphone and wait for the second Enter.
3. Stop the microphone, transcribe, parse, and print the result.
4. If a command exists, write it to standard input as one line, then flush.
5. On `s`, send STOP without using the microphone.
6. On `q`, close stdin and end the session.

The robot prints its log lines in the same window. The app captures stdout, and stderr is inherited by the console, so ROS 2 log messages stay visible either way.

**Timing rules**: two rules protect the link.

- **The 0.5-second stale rule**: the controller timestamps each line when it reads it. A non-STOP line older than 0.5 seconds is dropped. This stops an old command from starting motion after a long pause or a slow recognition step.
- **STOP is always accepted**: the stale rule does not apply to STOP. A stop must never be ignored because it is old.

The 0.5-second clock starts when the line reaches the controller, not when the user starts speaking. It is a queue-age guard, not a measure of recognition delay.

On exit, closing stdin makes the controller's reader thread finish. The main loop sees the closed flag and calls `stop("Controller exiting")`, which publishes zero velocity. The same happens on Ctrl+C.

**The WSL launcher**: `turtlebot.sh` is an alternative launcher for a WSL setup [2]. It checks for odometry, starts `turtlebot3_bringup` if needed, waits for `/odom`, and then runs the same `speech_drive.py` with the configured domain, model, LiDAR model, and namespace. WSL did not work on the demo PC, so we used the direct PowerShell path instead.

One cosmetic issue remains: the app prints `Connecting to turtle3` for every robot. The SSH destination is still the argument, so the connection is correct. Only the message is stale.

### 3.5 Robotic platform and ROS 2 environment

The course provided the TurtleBot3 Burger and its ROS 2 Jazzy environment. The existing software reads the sensors and drives the wheels in response to velocity commands. Our project used those interfaces to control the robot from spoken commands. Table 5 summarizes the hardware and the configuration used for the demo.

**Table 5** — TurtleBot3 hardware and demo configuration

| Component | Detail |
|---|---|
| Base | TurtleBot3 Burger, model name `burger` |
| Drive | Two Dynamixel wheels with encoders |
| Control board | OpenCR, seen by the Pi as `/dev/ttyACM0` |
| Computer | Raspberry Pi, Ubuntu 24.04, ROS 2 Jazzy |
| LiDAR | LDS-02, seen by the Pi as `/dev/ttyUSB0` |
| IMU | On the OpenCR board |
| ROS domain | 3 for the demo |

#### Starting the robot

We started the existing TurtleBot3 software on the Raspberry Pi using the launch file provided by ROBOTIS [3].

```bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=3 TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_bringup robot.launch.py
```

**Table 6** — Processes started by the TurtleBot3 launch file

| Process | Job |
|---|---|
| `robot_state_publisher` | Reads the robot URDF and publishes the coordinate frames and transforms. |
| `ld08_driver` | Talks to the LDS-02 LiDAR and publishes `/scan`. |
| `turtlebot3_ros` (`turtlebot3_node`) | Talks to the OpenCR, reads the encoders and the IMU, publishes odometry and sensor state, and subscribes to velocity commands. |

#### Verifying the ROS 2 interfaces

On `turtle6`, the startup log confirmed that the OpenCR board and LiDAR were connected, the gyro had finished calibrating, and the differential-drive controller had initialized odometry. We then ran `ros2 topic info -v /cmd_vel` to check which message type the base expected.

```text
Type: geometry_msgs/msg/TwistStamped
Subscription count: 1
Node name: turtlebot3_node
```

The base subscribed to `TwistStamped`, so the motion controller had to publish that same message type. A publisher using `Twist` would be incompatible even if it used the correct topic name.

**Table 7** — ROS 2 interfaces used in the project

| Node | Publishes | Subscribes |
|---|---|---|
| `turtlebot3_node` | `/odom`, `/imu`, `/sensor_state`, `/battery_state`, `/joint_states`, plus robot transforms | `/cmd_vel` (`TwistStamped`), `/motor_power`, `/reset`, `/sound` |
| `ld08_driver` | `/scan` | — |
| `robot_state_publisher` | Robot transforms and the robot description | `/joint_states` |
| `voice_motion` | `/cmd_vel` in live mode, or `/test_cmd_vel` in preview | `/voice_command`, `/scan`, `/odom`, `/imu` |
| `command_listener` (debug) | — | `/voice_command` |

The first three nodes in Table 7 belong to the provided platform. The last two are project nodes. We used `command_listener` to check incoming command words during development. The `voice_motion` node runs the controller described in Section 3.6.

The controller and the base ran on the same Raspberry Pi with `ROS_DOMAIN_ID` set to 3. The laptop sent command words over SSH, so it did not need to join the ROS 2 network.

### 3.6 Motion controller design and implementation

*Author: Nomi Wang.*

I designed and implemented the `voice_motion` ROS 2 node in `motion_control/voice_motion.py`. The laptop sends a single word such as `FORWARD`. My controller decides whether the robot can begin moving, publishes velocity commands while the movement is active, and uses sensor feedback to determine when to stop.

#### Command handling

I first used the `/voice_command` topic to test the robot with typed commands before integrating speech recognition. The final controller accepts both `std_msgs/msg/String` messages on that topic and command words from the SSH session through standard input. Both paths use the same `command()` method.

For standard input, the controller records when each line arrives and discards motion commands that have waited more than 0.5 seconds before processing. This check applies only to the local input queue. It excludes recognition and network delay, and direct ROS messages bypass it.

I gave `STOP` priority over all other commands. It bypasses the age and sensor checks, clears the active movement, and publishes zero velocity. For other commands, the controller accepts only `FORWARD`, `BACKWARD`, `LEFT`, and `RIGHT`. It logs and ignores unknown words. If the robot is already moving, the controller ignores new motion requests so they cannot start unexpectedly after the current movement ends.

#### Sensor validation and obstacle detection

I subscribed to `/scan` (`LaserScan`), `/odom` (`Odometry`), and `/imu` (`Imu`) using the ROS 2 sensor data quality of service profile. Each callback updates the latest measurement and its status. The controller checks the required sensors before starting a movement and every 0.05 seconds while moving.

| Command | Required inputs | Measurement used to stop at the target |
|---|---|---|
| `FORWARD`, `BACKWARD` | `/scan` and `/odom` | Displacement from the starting position |
| `LEFT`, `RIGHT` | `/scan` and `/imu` | Accumulated change in yaw in the commanded direction |

Each required sensor must have provided valid data within the previous second. I reject odometry readings with nonfinite x or y coordinates. For the IMU, I reject unavailable orientation data indicated by a covariance entry of −1, nonfinite quaternion components, and quaternions with a near-zero norm. Missing or stale data prevents a movement from starting and stops one already in progress.

I used the full LiDAR scan because the robot can reverse and turn in place. The scan callback discards nonfinite readings and ranges outside the sensor's reported limits. It then assigns each valid beam to one of four 90° quadrants using the beam angle and tracks the shortest valid range across the entire scan.

The controller requires at least one valid return in each quadrant and a minimum range greater than 0.30 m. If either condition fails during motion, the scan callback issues a stop immediately. For example, the following message indicates that all four quadrants had returns, but the nearest object was within the stopping threshold.

```text
LiDAR stop: nearest=0.245 m, observed quadrants=4/4
```

This choice has a tradeoff. An open area can produce no returns in one quadrant, and an object beside the robot can block a forward command. I treated both cases conservatively because the same clearance check applies to every movement.

#### Motion control and feedback

Once a command passes the checks, the controller records the starting position, resets the accumulated turn, and sets a 10-second deadline. A 20 Hz timer publishes a freshly timestamped `TwistStamped` message on each active control cycle. I used a fixed velocity command for each movement. Sensor feedback determines when to stop. The controller does not use PID control or reduce the commanded speed as the robot approaches the target.

For forward and backward motion, I set linear.x to +0.05 m/s for forward motion and −0.05 m/s for backward motion. At each timer tick, the controller calculates the displacement from the starting odometry position (x₀, y₀) to the current position (x, y).

d = √[(x − x₀)² + (y − y₀)²]

The displacement magnitude is independent of direction, so both commands use the same stopping condition. When the displacement reaches or exceeds 0.30 m, the controller publishes zero velocity and logs “Distance target reached”. At the commanded speed, the move takes about 6 seconds. The 10-second deadline limits the duration if the measured displacement never reaches the target.

For left and right turns, I set angular.z to +0.30 rad/s for a left turn and −0.30 rad/s for a right turn. The IMU callback converts the orientation quaternion to yaw and accumulates the signed change between consecutive readings. I wrap each change to the interval from −π to +π before adding it to the total. For example, a change from +179° to −179° represents a 2° left turn. Direct subtraction would give −358°.

The controller stops when the accumulated yaw reaches +90° for a left turn or −90° for a right turn and logs “Turn target reached”. At 0.30 rad/s, a 90° turn takes approximately 5.24 seconds. As with translation, the measured motion determines completion and the deadline limits the duration.

#### Preview, live operation, and stopping

I used two output topics to test the controller before driving the base. In preview mode, the controller publishes to `/test_cmd_vel`. With the robot stationary, a `FORWARD` command produces a velocity request of 0.05 m/s, but the odometry position stays the same. The controller therefore reaches the 10-second deadline and logs `Motion timeout`. This explains the preview result in Section 4.4.

With `--live` enabled, the controller publishes to `/cmd_vel`, which the base subscribes to. When a stop condition occurs, the controller clears the active movement and publishes a zero-velocity message.

**Table 8** — Conditions that stop an active movement

| Trigger | Controller response |
|---|---|
| `STOP` from either input, including the laptop's `s` shortcut | Stops immediately, regardless of sensor status or command age |
| Valid LiDAR return at or below 0.30 m, or a quadrant with no valid return | Stops in the scan callback |
| A required sensor becomes unavailable or stale | Stops at the next control tick |
| The 10-second deadline expires | Stops and logs `Motion timeout` |
| Odometry displacement reaches 0.30 m | Stops and logs `Distance target reached` |
| Accumulated yaw reaches 90° in the requested direction | Stops and logs `Turn target reached` |
| `q`, Ctrl+C, or normal closure of standard input | Stops during shutdown and logs `Controller exiting` |

A normal SSH disconnect closes standard input and allows the controller to run its shutdown routine. An abrupt disconnect can terminate the process before it publishes the final zero-velocity message. The 10-second deadline depends on the controller continuing to run.

### 3.7 One command from start to finish

**Table 9**: A live forward command, step by step.

| Step | Where | What happens |
|---|---|---|
| 1 | Laptop | The operator presses Enter. The app prints `Speak, then press Enter`. |
| 2 | Laptop | The microphone opens and records mono 16-bit PCM at the device rate. |
| 3 | Laptop | The operator says "move forward" and presses Enter. The stream closes. |
| 4 | Laptop | Vosk transcribes the clip and returns `move forward`. |
| 5 | Laptop | The parser normalizes the text and returns `FORWARD`. The app prints `Heard 'move forward' -> 'FORWARD'`. |
| 6 | Laptop | The app writes `FORWARD` to standard input and flushes. |
| 7 | Robot | The controller's reader thread timestamps the line and puts it in a queue. |
| 8 | Robot | The main loop checks the age. The line is fresh, so `command('FORWARD')` runs. |
| 9 | Robot | The gate checks `/scan` and `/odom` freshness and LiDAR clearance. Both pass. |
| 10 | Robot | The controller records the origin, sets a 10-second deadline, and logs `Starting FORWARD`. |
| 11 | Robot | Every 0.05 seconds, the controller publishes `TwistStamped` with `linear.x = 0.05` on `/cmd_vel`. |
| 12 | Robot | `turtlebot3_node` receives the command and drives the OpenCR and the wheel motors. |
| 13 | Robot | The wheels turn, the encoders count, and `/odom` reports a changing position. |
| 14 | Robot | When the distance from the origin reaches 0.30 m, the controller publishes zero and logs `Distance target reached`. |
| 15 | Laptop | The operator can speak again, or press `q` to end the session. |

For a turn, steps 9 to 14 use `/imu` instead of `/odom`, and the stop condition is 90° of accumulated yaw. For `stop`, the controller skips the gate and publishes zero immediately.

The nominal forward action takes about 6 seconds. The nominal 90° turn takes about 5.24 seconds. The actual time depends on wheel slip, odometry, IMU behavior, and the 20 Hz tick. One forward trial reached 0.301 m of odometry travel at a 0.30 m target. That is a single trial, not a reliability result.

### 3.8 Safety design

The system has several independent layers. No single layer is trusted on its own.

1. **Preview by default**: live mode needs the explicit `--live` flag. Preview cannot move the base because the base does not subscribe to `/test_cmd_vel`.
2. **Exact phrases only**: a misheard phrase becomes no command, not a guess. Negations and two-command sentences are rejected.
3. **One command at a time.** The controller ignores motion requests it processes during an active movement. It does not save them for the next movement.
4. **STOP has priority**: it bypasses the stale-command rule and works while a motion is active.
5. **Sensor freshness**: the controller refuses to start, and stops an active motion, if `/scan` and the needed motion sensor are missing or older than 1 second.
6. **LiDAR stop.** The controller stops if a valid return is at or below 0.30 m or if any quadrant has no valid return.
7. **10-second deadline**: every motion has a hard time limit, even if the distance or angle never reaches its target.
8. **Fresh stamped commands**: the controller publishes a new timestamped `TwistStamped` at 20 Hz. It does not rely on one long-lived command.
9. **Operator control**: the `s` key sends a keyboard stop. `q` ends the session and stops the controller. The robot has a physical power switch.

The LiDAR layer is a stop aid, not a guarantee. A 2D LiDAR scans one horizontal plane. It can miss low objects, glass, thin chair legs, and objects below or above the scan plane. It also cannot see an object that appears after one scan and before the next. The controller stops when it sees a close object; it does not plan a path around it. The operator must still keep the floor clear and watch the robot.

The Ethernet cable is a real example. In a live turn test, the revised controller stopped during the turn when it detected the cable. That is the intended behavior: the cable entered the scan and the LiDAR stop fired.

## 4. Experiments and Results

### 4.1 Automated tests

On the demo PC, the test suite gives:

```text
117 passed in 0.63s
```

The tests use fakes for the microphone and the Vosk decoder, so they are fast and repeatable.

**Table 10**: What the automated tests cover.

| Test area | What it checks |
|---|---|
| Parser | Accepted phrases, case and whitespace, trailing punctuation, negations, two-command sentences, extra words, empty text |
| Microphone | Mono 16-bit capture, cleanup, cancel, overlong clips, device errors, double start, failed start |
| Recognizer | Segment joining, one decoder per utterance, the clip's sample rate, silence, empty final text, decoder errors, missing model |
| Push-to-talk | Key repeats, busy state, cancel during recording, cancel during processing, one outcome per utterance, duplicate completion |
| Diagnostics | WAV round trip, rejection of stereo WAV files |
| Experimental amounts | Number words, decimals, units, bounds, opt-in behavior, one final outcome |

### 4.2 Coverage gaps

The tests do not cover:

- Real Vosk accuracy across speakers, accents, or noise. The informal check used one speaker and one room.
- Tkinter event handling on the demo laptop.
- ROS 2 message delivery or timing.
- The physical robot, wheel slip, or LiDAR behavior.
- End-to-end delay from the end of speech to the first wheel motion.

The 117 number is a code test result, not a robot reliability result.

### 4.3 Hardware and speech evidence

We recorded these observations.

- In one forward trial, wheel odometry reported 0.301 m at a target of 0.30 m.
- In a later live test, the controller stopped during a turn when it detected the Ethernet cable.
- At the final demo, all five commands ran live on the robot.
- In an informal speech check, about one in three utterances produced the correct transcript. Every transcript that was correct produced the correct motion.

**Table 11**: The recorded results.

| Measure | Result | Sample |
|---|---|---|
| Forward distance, from odometry | 0.301 m at a 0.30 m target | 1 run |
| Correct transcript | About 1 in 3 utterances | Informal check |
| Correct motion after a correct transcript | 100% | Informal check |
| Live commands at the final demo | 5 of 5 | 1 demo |
| Automated tests | 117 passed | Full suite |

The speech numbers come from an informal check, not a controlled trial. The sample is small. The speakers and the noise level were not varied on purpose, and no delay was recorded. They show where the weakest part is, not a reliability figure.

These observations show that the command path, the odometry stop, the LiDAR stop, and all five commands have worked on hardware. They do not prove repeatability.

### 4.4 Final robot check

On the demo robot `turtle6`:

- The bring-up opened `/dev/ttyACM0`, changed the baud rate, calibrated the gyro, found the LDS-02 on `/dev/ttyUSB0`, and started the differential-drive controller.
- `/cmd_vel` had type `geometry_msgs/msg/TwistStamped` and one subscriber, `turtlebot3_node`.
- `/odom` published a valid pose.
- A preview FORWARD produced `linear.x: 0.05` on `/test_cmd_vel` and then `Motion timeout` after 10 seconds. The wheels did not turn. This is the expected preview result, because the base ignores `/test_cmd_vel`.

Live motion on `turtle6` was not part of that check. The final demo was a separate session, and it ran all five commands live. The preview result confirms the voice-to-controller path and the message type. It does not confirm wheel direction, turning direction, or live stop distance.

## 5. Discussion

### 5.1 What worked

Six parts worked as designed:

- **The parser stayed strict**: negations, two-command sentences, and extra words all returned no command in the tests. A rejected phrase sent nothing to the robot.
- **The link was simple to operate**: the `READY` handshake caught a dead SSH session before the operator typed a command. Closing stdin stopped the controller.
- **The sensor gate refused bad starts**: a missing or stale `/scan` or motion sensor blocked the command instead of moving.
- **The LiDAR stop fired on a real obstacle**: during a live turn, the scan saw the Ethernet cable and the robot stopped.
- **The odometry stop met its target once**: the forward trial reported 0.301 m for a 0.30 m goal.
- **All five commands ran live**: the final demo executed forward, backward, left, right, and stop on the robot.

The automated suite supports the code claims: 117 tests pass in under a second. The suite covers the parser, the microphone, the recognizer adapter, push-to-talk, diagnostics, and the amounts prototype.

### 5.2 What did not work

**The recognizer was the weakest part**: in the informal speech check, about two in three utterances produced a wrong or empty transcript, so the robot stayed still. The cause is the model, not the parser. `vosk-model-small-en-us-0.15` is a small model, and the microphone and the room were not controlled. The parser did its job: a wrong transcript became no command instead of a wrong movement. A larger model, a headset microphone, or a recognizer limited to the five phrases would be the next test.

**Backward is a special case**: the bridge maps `move backward` before the parser is called, and the parser has four commands. A transcript with a trailing period therefore loses backward, and the dry-run window cannot produce it.

**Preview can look like a fault**: a preview FORWARD publishes 0.05 m/s, odometry never changes, and the controller logs `Motion timeout` after 10 seconds. This is correct, but it caused confusion in the first rehearsal until the reason was clear.

**The measurement plan was not done**: the proposal promised 48 supported-command trials, with accuracy and median delay for quiet and noisy conditions. No such trial set exists. The report can describe one 0.301 m run and two stop events, not a rate.

### 5.3 Was the MVP met?

**Table 12**: The minimum viable project, as planned, and the result.

| MVP item (from the proposal) | Result |
|---|---|
| Five spoken commands on one physical TurtleBot3 | Met. All five commands ran live at the final demo. |
| An unsupported phrase leaves an idle robot stationary | The parser rejects it in tests, and a wrong transcript sent no command in the informal check. |
| A box interrupts forward motion | Not confirmed. An earlier session reported a collision, but we have no scan data or log for it. The LiDAR stop did fire on a cable. |
| The keyboard stop works with the speech app closed | Implemented in the controller. No recorded hardware trial. |
| 48 trials with accuracy and median delay | Not done. The informal check gives about one correct transcript in three, with no delay data. |

The MVP is met in function and not in measurement. All five commands ran live, and the safety rules are in the code. The planned 48-trial measurement was not done, so the project cannot state an accuracy rate or a median delay.

### 5.4 The stretch goal

The stretch goal was spoken distances and angles, such as "move forward fifty centimeters". The parser prototype accepts these phrases behind the `--experimental-amounts` flag. The demo and the robot controller do not use amounts. The goal was not delivered. The team dropped it first, as the risk plan expected.

### 5.5 Limits and the evidence gap

**Table 13**: Current limits and possible next steps.

| Limit | Effect | Possible next step |
|---|---|---|
| Exact phrases only | Natural sentences and extra words are rejected | Keep the strict demo interface; add a separate, tested natural-language mode later |
| Backward is a bridge alias | The window cannot produce `BACKWARD`; a trailing period can reject it | Move backward into the parser and test it like the other four commands |
| No spoken amounts in the demo | "Move forward fifty centimeters" is rejected | Agree on a ROS payload with the team, then add it to the controller and tests |
| 8-second recording cap | A long utterance ends the command-line session | Catch the capture error and return to the menu without closing SSH |
| Fixed 0.05 m/s and 0.30 rad/s | No speed control and no ramp | Add a tested speed limit and acceleration profile |
| Fixed speed until the stopping threshold | The robot can overshoot the target while slowing to a stop | Reduce speed as the remaining distance or angle decreases and measure the final error |
| LiDAR is a single plane | Low, glass, and thin objects can be missed | Add a second sensor or a physical bumper; keep the operator watch |
| Hard SSH drop | The final zero may not be sent if the remote process is killed | Add a robot-side watchdog that stops after a short command gap |
| `TwistStamped` only | Older `Twist` images will not connect | Check the message type at startup and select the matching message |
| Hard-coded "Connecting to turtle3" message | Cosmetic confusion on other robots | Print the actual SSH destination |
| Link-local IPv6 address | The address includes the PC's interface index and can change | Use a stable hostname or IPv4 address, or a key-based SSH config |
| WSL dependency in `turtlebot.sh` | The launcher cannot run on a PC with broken WSL | Use the direct PowerShell path, or port the launcher checks to PowerShell |
| No persistent PC log | The terminal output is the only record | Write each transcript, command, and result to a timestamped log file |
| No end-to-end delay measurement | We cannot state a speech-to-motion delay | Add timestamps at end of speech, command send, command receive, and first velocity |
| One robot, one controller | No multi-robot coordination | Use namespaces and one controller per robot |

The most important next step is not a new feature. It is more trials. The system has a clear design and passing unit tests, but the public evidence is a small number of hardware runs. A useful trial sheet would record, for each run:

- Speaker and environment.
- Intended phrase.
- Final transcript.
- Command or rejection.
- Time from the end of speech to the first velocity message.
- Start position and stop position.
- LiDAR stop events.
- Any wheel slip or unexpected motion.

That data would turn the current design claims into measured reliability claims.

### 5.6 Why the gap

Three reasons explain the missing measurement. First, the plan put the trials in the last week, after the demo version was frozen. The last week went to integration fixes: the LiDAR stop, the WSL path, and the velocity message type. Second, the trial plan needed the robot, both speakers, and two noise conditions in the same sessions, and we did not schedule those sessions. Third, the report work started after the demo, which left no time to run new trials.

## 6. Conclusion and Future Work

### 6.1 Conclusion

The system meets the project goal. A person can speak one of five phrases and the robot moves a fixed distance or angle, or stops. The five phrases are recognized offline, checked against an exact table, and sent over SSH as one short line. The robot then applies its own checks before it moves. Preview mode cannot move the robot, and live mode needs an explicit flag. The safety layers cover the expected faults: unclear speech, a stale sensor, a close object, a long delay, and a lost link.

The evidence supports the design, not the reliability. The automated tests pass, and the hardware observations show that the command path, both stop types, and all five commands have worked. The trials were few. The small speech model returned the correct transcript about one time in three, and repeatability and speech-to-motion delay are still unmeasured. The next useful work is more trials with recorded data, not another feature.

### 6.2 Future work

Four steps would turn this design into a measured system.

1. **Run the trial sheet in Section 5.5**: use both speakers, a quiet condition and a noisy condition, and record the transcript and the delay for every run. This is the missing MVP measurement.
2. **Improve stopping accuracy.** Use the remaining distance or angle to reduce commanded speed near the target. Compare the current and revised controllers over repeated 0.30 m moves and 90° turns. Measure the final position and heading independently of the onboard sensors, and retain the 10-second timeout.
3. **Add a robot-side watchdog**: if no command arrives for a short time, publish zero. This covers the case where the SSH process is killed before its cleanup code runs.
4. **Write a log file on the laptop**: record each transcript, command, and result with a timestamp, so a later trial set has data to analyze.

Spoken amounts stay a stretch goal. The local prototype is ready. The ROS payload and the controller change are not.
