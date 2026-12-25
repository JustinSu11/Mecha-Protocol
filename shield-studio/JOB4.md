# The shield, fourth and last look (10 minutes at most)

The hexagons are fainter now, and a breaking shield has no holes on the side in sight. And one question is open: at a low graphics level, does the bubble vanish earlier than its mech?

## Hard limits

Those of `JOB.md`, and no upload at all. Justin may have a Studio window of their own open: never touch, focus, cover or close it, and don't take the mouse. The graphics level goes back at the end.

## Steps

1. Update your worktree of `tmp/shield-studio`, `rojo build`, `lune run shield-studio/place.luau <the same map copy> code.rbxl shield-test-4.rbxl`. The meshes come from their ids now, so nothing goes into the Studio folder. Open it in your own window, Play with one player, and wait as in `JOB.md`, step 5.
2. On the client `workspace:SetAttribute("CombShow", name)`, wait for `COMB READY <name>`, one still each within 20 seconds: `Hit 0.12`, `Hit 0.3`, `Break 0.1`, `Break 0.19`, `Break 0.25`, `Break 0.45`.
3. **Graphics level 1**, in this Play. One still each: `At 150`, `At 200`, `At 250`, `At 300`, `At 350`, `At 450`. Both mechs look the same size in all of them. Write down for each: do the mechs show, all of their parts, and do their bubbles show? If a bubble is missing where its mech shows, take `Hit 0.12` at level 1 too.
4. The same at **level 3**: `At 300`, `At 600`, `At 1000`.
5. Level back, `CombShow` to `""`. Collect the lines and errors as in `JOB.md`, step 9. Close your window without saving. Stills (JPG, each under 900 KB), `table.md` and `log.txt` into `shield-studio/result-4/`, push only `tmp/shield-studio`, report in a few lines.
