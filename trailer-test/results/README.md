# Filming test, 2026-12-22

One take in the arena on a local copy with dev c3ee7592, one player, `BotTest = 5`, other Studio windows running. Stopped early on request: no dock clips, no OBS clip, no second take.

| Clip | Seconds | Frames in the file | Unique frames (mpdecimate) | Unique a second | Film.client: frames, slowest |
|---|---|---|---|---|---|
| orbit | 6 | 360 | 190 | 32 | 214, 209 ms |
| low | 5 | 300 | 134 | 27 | 138, 178 ms |
| chase | 8 | 480 | 55 | 7 | 57, 1076 ms |
| wide | 6 | 360 | 138 | 23 | 144, 195 ms |
| hud | 10 | 600 | 311 | 31 | 353, 146 ms |

- The cut points come from timestamps and can be a fraction of a second off.
- The recorder made 3336 frames in 57.9 s and dropped 7. The game was the slow part: with no recorder running it measured 60 a second before the take and 4 to 42 after it.
- Clips here are re-encoded (x264, crf 16). The take itself was h264_nvenc at qp 14.
- `record.ps1` and `FilmTools.cs` next to this folder are the recorder: ffmpeg `ddagrab` for the picture and Windows process loopback for one Studio's sound. The window handle, process id and offsets have to be set for each window.
- The raw take also held 144 pixels of desktop under the game view, because `$h` and `$H` are the same variable in PowerShell. That is cropped out here. The script was fixed after the take and has not been run since.
