# Experimental spoken distances and angles

This is a local dry-run prototype, not an agreed ROS interface. AGENTS.md's four-command proposal is unchanged. Coordinate with Nomi before adding or publishing any parameterized ROS values. No ROS, SSH or movement code is included in this update.

## Run on Windows

From the repository root, with the already-installed Vosk model and voice dependencies:

```powershell
conda activate robotics
python -m pytest -q
python -m voice_control.app --experimental-amounts
```

Without the flag, the original four phrases remain the only accepted commands. In experimental mode, hold SPACE, wait for recording, speak a single complete phrase, then release. The window shows the transcript and candidate command value. No command is transmitted. For a recorded WAV, use `python -m voice_control.diagnostics transcribe test.wav --experimental-amounts`.

## Proposed protocol (not approved)

| Phrase | Dry-run value | Units / intent |
|---|---|---|
| move forward | FORWARD | Existing default 0.30 m |
| turn left / turn right | LEFT / RIGHT | Existing default 90 degrees |
| stop | STOP | Existing cancellation |
| move forward fifty centimeters | FORWARD:0.5 | meters |
| move forward zero point two five meters | FORWARD:0.25 | meters |
| move forward one meter | FORWARD:1 | meters |
| turn left forty five degrees | LEFT:45 | degrees |
| turn ninety degrees right | RIGHT:90 | degrees |
| turn right one hundred and twenty degrees | RIGHT:120 | degrees |

Numbers can be written as digits or conventional English words. The decimal marker is `point` followed by individual digits (e.g. `zero point two five`); standard numeric decimals also work. Hyphenated tens such as `forty-five` are supported. Units must be explicit. Singular and plural are accepted. No implicit units, fractions such as `half a meter`, feet, compound instructions, negative values, or approximate language. These limits are proposal-level guards, not verified safe operating limits: forward 0.05–1.00 m in exact centimeters, turns 1–180 whole degrees. Values outside the bounds or precision are rejected, not rounded or clamped. Both turns are relative, not absolute headings. No robot-side interpretation has been implemented.

## TDD evidence

Original baseline: 48 tests passed in this Linux container before changes. The original Windows run was reported as 48 passed in 0.52 s. New test cases were written first; red run: 67 failed, 2 passed (the new keyword/CLI option was not implemented). Green: 69 new tests passed. Full suite: 117 passed in this Linux container. Logs: `06-amounts-red.txt`, `06-amounts-green.txt`, `06-amounts-full.txt`. These are tests of typed transcripts, simulated recognizer/microphone, one-outcome behavior, and WAV diagnostic CLI wiring; no actual Vosk inference, GUI event testing, ROS or physical robot testing was performed for this extension. No additional library dependencies or downloaded assets are required.

## Manual checks

Repeat the table above with real speech. Also try `don't move forward fifty centimeters`, `turn left 45 degrees and turn right 90 degrees`, `move forward two meters`, `move forward four centimeters`, `turn right 360 degrees`, `turn left ninety`, and `move forward 50` (all should reject if transcribed correctly). Record the exact transcript, expected command, actual command/rejection and recognition time. Test both speakers, including noise and offline conditions. If a phrase is misrecognized as another valid command, count it as a wrong command or false activation, not a success. The recognition+parsing timer is not end-of-speech-to-publication latency. Before real motion, coordinate payload syntax, units, limits and controller behavior with Nomi; verify the topic with motors idle and retain independent stop and obstacle overrides.
