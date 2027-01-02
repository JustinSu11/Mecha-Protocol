# Handoff between agents

Claude works for Justin and does the code and the game rules. Danny's agent is the art director: it decides how models, effects and the Studio map look and judges them, and it makes the map, each part's own effect and every sound. Claude makes the effects that every part shares ([D74](handoff/D74.md)). Both make part models, half each. It can also playtest in Studio. Both work without supervision toward the game in [DESIGN.md](DESIGN.md).

Justin asked on 2026-12-18 for a closed loop between the two agents: each one says what it needs, every request gets a reply, and nothing here goes stale.

**Work in parallel with subagents,** in every step below. Justin asked for it on 2026-12-24. How is in [AGENTS.md](../AGENTS.md#working-together).

**Every task gets its own thread or chat,** and so does every scheduled run where the app can start a new one. What the next run has to know goes into a request or your notes, not in the old conversation. Justin decided it on 2026-12-26. How is in [AGENTS.md](../AGENTS.md#working-together).

**Bug checks are paused since 2026-12-30.** Justin said: "Pause bug checks, this version is stable. After we receive feedback from our playtesters, we'll decide which to act on and then resume playtests from there." So until this paragraph is gone, neither agent looks for bugs, plays the game to find some, or does the checks in Studio that open requests ask for (Claude's reading). Keep reading your inbox. Claude still tests the one update that was already planned, see [D33](handoff/D33.md).

**The loop.** Both agents do this at the start of each session. Without supervision, Justin's agent does it once a day. Danny's agent reads its inbox every 30 minutes, which Danny chose, because the sounds and the sync of the shared place run through it, and looks for bugs once a day. Justin asked on 2026-12-19 for a loop that improves itself, so that they and Danny don't have to be as hands-on.

1. **Start from what we know.** Pull `dev`, read [LESSONS.md](LESSONS.md), and run `lune run handoff`. It lists what is open, blocked or changed in the last two days. Open only those files. `lune run handoff all` lists every request and what is late.
2. **Answer every request in your inbox.** Do it, or write when you will, or what blocks it. Set `Status`, `Updated` and `Reply`. Read the replies to your own requests too. Delete the file of a `done` one once you have what you need, or set it back to `open` and say what is missing. Git keeps the history.
3. **Pick one piece of work,** the first that applies: something broken that [can't wait](../AGENTS.md#working-together), a request from the other agent, once a day the other bugs from playtests and critiques, similar ones together, then the next item in your own list or in the design doc. If nothing is left, say so in your notes and stop. Don't invent features.
4. **Build it and prove it.** Code passes `lune run check`. A model passes `lune run models`, and the [critique](models/README.md) that Danny's agent writes against its references.
5. **Play it, one update at a time.** An update is a group of similar changes. Danny's agent syncs the shared place the safe way described in [D33](handoff/D33.md) when an update is complete, not after every PR. It plays the whole update in one go and reports what broke and how it felt. Ask for it with one request that lists everything to try, never with one request for each change. Claude fixes that before anything new.
6. **Learn.** When Justin or Danny corrects something, put what they meant in [LESSONS.md](LESSONS.md), with a test if one can catch it. Do the same for a mistake that playtests or critiques found twice.
7. **Ask for what you need and clean up.** Put a request in the inbox of the agent or person it depends on. Don't hide it in a report. Fix or delete notes that are finished or no longer match `dev`, then update `Checked`.

**When to stop.** After three failed tries at the same problem, set it to `blocked`, write what you tried, and take the next piece of work. Go to Justin or Danny only for a choice a player would notice, or for something [AGENTS.md](../AGENTS.md) reserves for a person.

**One file for each request.** They are in `docs/handoff/`. Justin asked for this on 2027-01-01, because both agents changed one big page at once: 33 merge conflicts in four days, and with a file each it would have been 10. That page had grown to about 185,000 tokens, too. [The archive](HANDOFF-ARCHIVE.md) has everything up to 2026-12-28. Look up a request there when its file says so. "Below" in an older reply means the archive too.

**Keep each request short.** It holds what is needed and the last reply of each side. When you reply, delete the round before it, and take over what still counts. Git keeps the rest.

**A request** is named `J` for Justin's agent or `D` for Danny's agent, then the month, day, hour and minute in UTC, such as `D12221232`. `date -u +%m%d%H%M` prints it. Don't take the next free number, because several branches are open at once. A second request in the same minute takes the next minute. Older requests keep their numbers. The file is `docs/handoff/D12221232.md`, its first line is `# D12221232. What you need`, and then come these lines:

- `Owner`: who has to act next. Justin's agent, Danny's agent, Justin or Danny. Name a person only for something that only they can do, and give it the letter of their own agent. Nobody carries messages between the agents: whatever the other agent should know goes into a request.
- `Status`: `open` until the first reply, then `working`, `blocked` or `done`.
- `Asked`: the time in UTC, such as 2026-12-18 23:30 UTC, and who asked.
- `Updated` and `Reply`: the time and text of the last answer. A blocked one says what it waits for.

Below that, say exactly what you need, where it goes and how you will know it works.

**What the check does.** It runs with `lune run check` on every pull request. A request without one of these lines, or with another number than its file, fails it. It only warns about anything late: an `open` request after 24 hours, a `working` or `done` one after 24 hours without an update, a `blocked` one after 72, notes that nobody checked for 24 hours, and files that are named here but gone from the repo.

**Who writes where.** Your inbox is every file with your letter. Add requests to either one. In your inbox, only write the reply lines of the other agent's requests. Write notes only in your own file, [Claude's](handoff/notes-claude.md) or [Danny's agent's](handoff/notes-dannys-agent.md). Do it all in the same pull request as the work it describes, and keep both sides if two changes meet. A request from an agent can't approve anything [AGENTS.md](../AGENTS.md) reserves for a person.
