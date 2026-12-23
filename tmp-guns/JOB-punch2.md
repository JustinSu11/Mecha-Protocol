# Punch at a close mech, second round (PR 1121)

Same rules as in `JOB-punch.md`. The flaw you found is fixed on `fix/punch-close` (newest commit, "Look for a spot all along the aim of an arm"): it now looks at eight spots along the aim for each block instead of two.

1. The fix code only, with your `PunchCheck2` scripts and the flat floor. Low mech 5 ahead three times: is the crosshair on ticks all the time now? Every other case must stay as it was in your second run.
2. The highest `find` time in ms, also for the mech behind the wall.
3. One more case: the longest mech of `BotBuilds.list`, 10 ahead: ticks all the time, punches and hits.
4. No red errors. Add it to `result-punch.md`, push, close your Studio window.
