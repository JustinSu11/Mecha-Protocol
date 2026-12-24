# Job 18: fifth recording, meant as the clip Justin sees (local copy only)

The fog fix worked, the moon is clear now. Your cameras at the height of the roof were right: the newest commit of `feat/crate-films` puts "ready" and the breaking moon there, closer to the mech. The pieces of the moon also keep flying, and the lamps on the last picture are as low as in your version.

1. Take the new commit, without changes of your own.
2. **The recording needs its sound.** `film15/forbidden.mp4`, `film16/forbidden.mp4` and `film17/forbidden.mp4` are silent (loudest point -84 dB), `film16/forbidden-2.mp4` has it. Before you push, check `ffmpeg -i <file> -af volumedetect -vn -f null -`: `max_volume` has to be above -20 dB. Record again if it isn't.
3. Record it while nothing else of yours runs on the PC, and check that the frames stay near 60. Say what slowed film17 down, if you know.
4. Push `crate-film/out/film18/forbidden.mp4` right away.
5. Then look at "ready" and the breaking moon. If the cannon isn't fully visible in front of the moon, change only those two cameras, record `film18/forbidden-2.mp4` with sound, and push the changed file.
