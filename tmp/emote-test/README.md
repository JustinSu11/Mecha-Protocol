# Two-player test of the emote wheel, the squad sign and teaming up

Plays the open steps of request D155 in Studio without anyone clicking: one server and two simulated players, about 4 minutes. Same method as `../clan-test` and `../wheel-test`, so run them one after the other.

1. In the open place's **edit** session, run `check.luau` with the Studio MCP tool `execute_luau` (datamodel Edit). It starts nothing. It says "ready", or that the place needs the newest `dev` (PR 972).
2. Run `run.luau` the same way. It returns at once and opens a server and two client windows.
3. Read the output until `EMOTETEST RESULT` shows, up to 8 minutes. Each line says PASS or FAIL.
4. "How the input went" and "called directly" say where a window got no real key or click. The code behind the button ran then, but the press wasn't tested.
5. Pictures, if `screen_capture` works on the client windows: after each `EMOTESHOT` line the windows stand still for 4 seconds. Most useful: `wheel`, both `own sign` ones, both `player 2 sees the sign` ones, `ride` and `change emotes`.
6. Check that `ServerScriptService.EmoteTest` and `StarterPlayer.StarterPlayerScripts.EmoteTest` are gone. Delete them if not, and nothing else.

It adds two scripts to the open place for about 20 seconds, edits no script of the game, and saves and publishes nothing. The saved order is checked in the save the server holds, turned into text and read back, not by joining again. Run it on a PC-sized window, because the emote names only have numbers there.

First run, 2026-12-22 (dev 5b480c14): 18 passed, 25 failed. Nearly all failures came from the test itself: Roblox refuses a simulated key 1, so Squad up was never chosen and the wheel stayed open for the steps after it. The test clicks the first slice now, closes a wheel that was left open, and skips steps that would prove nothing. Second run, same day (dev a000f754): 41 passed, 2 failed. The pilot's own sign was above the screen, because the dock pushes the camera close. Since `fix/own-squad-sign` the own sign is on the screen itself. The test checks where each sign is and that no match line covers it. Third run (dev 19dad097, PR 972): 33 passed, 6 failed. The own sign is readable. The rig hid the sign over the other pilot, and STATS covered it: `fix/squad-sign-others`. The 6 failures were Team up, because the test left player 2's camera facing away; it had passed in the second run. The test now turns the camera, checks the buttons too, and works on the phone wheel. This version has not run yet. Whether key 1 works for a real player can only be tried by hand.

Send the result lines to the thread "Add emote wheel with group finder" (cmsg_013YcjdT15FMYMxk1Hmrfr8tHfraB3ckiinVM15674WSMN).
