# Windows acceptance checklist (not yet executed)

Keep robot disconnected; the app is dry-run only. Record actual observations, not expected results as measurements.

- [ ] Install dependencies and model online; run pytest.
- [ ] Test Tkinter, select built-in microphone, record/play a local WAV.
- [ ] Transcribe that WAV; confirm the actual result and sample rate.
- [ ] Launch GUI and test all four supported phrases.
- [ ] Test negated phrase, multi-command phrase, unrelated speech, and silence. Expect rejection; log misrecognitions separately.
- [ ] Hold SPACE long enough to trigger repeat key events; expect one recording/outcome. Try holding past eight seconds; expect cancellation.
- [ ] Switch focus while recording; expect cancellation. Press ESC mid-recording; expect cancellation. Press during processing; expect no queued command.
- [ ] Test missing model and unavailable microphone (do not move the robot); expect no command output.
- [ ] Disable internet and repeat supported/rejected phrases with the local model.
- [ ] Later: both speakers in quiet and realistic demo noise; count wrong commands, missed commands, false activations separately. Publication and first-motion timing are separate future measurements.

Template for observations (leave cells empty until measured):

| Speaker | Environment | Intended phrase | Final transcript | Dry-run command or rejection | Recognition + parsing ms | Error type / notes |
|---|---|---|---|---|---|---|
| | | | | | | |
