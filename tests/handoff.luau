local HandoffRules = require("../.lune/handoffRules")

local NOW = assert(HandoffRules.time("2026-12-20 12:00 UTC"))
assert(NOW - assert(HandoffRules.time("2026-12-19 11:30 UTC, by Claude")) == 24.5 * 3600)
assert(not HandoffRules.time("2026-02-31 10:00 UTC") and not HandoffRules.time("yesterday"))

local function exists(path: string): boolean
	return path == "src/server" or path == "docs/DESIGN.md" or path == "AGENTS.md"
end

-- A request with everything in order. Each test changes one thing.
local function request(changes: { [string]: string }, title: string?): string
	local fields = { Owner = "Danny's agent", Status = "open", Asked = "2026-12-20 10:00 UTC" }
	for name, value in changes do
		fields[name] = value
	end
	local lines = { title or "# D7. Test the lifts" }
	for _, name in { "Owner", "Status", "Asked", "Updated", "Reply" } do
		if fields[name] and fields[name] ~= "" then
			table.insert(lines, `- **{name}:** {fields[name]}`)
		end
	end
	return table.concat(lines, "\n")
end

local CLAUDE, DANNY = "docs/handoff/notes-claude.md", "docs/handoff/notes-dannys-agent.md"

-- A whole handoff: the request D7, and the notes of both agents.
local function handoff(text: string?, notes: string?, checked: string?): { [string]: string }
	return {
		["docs/handoff/D7.md"] = text or request({}),
		[CLAUDE] = `# Notes\n- **Checked:** {checked or "2026-12-20 09:00 UTC"}\n{notes or ""}`,
		[DANNY] = "# Notes\n- **Checked:** 2026-12-20 09:00 UTC",
	}
end

-- Asserts how many problems and flags a handoff has, and that each text has `part` in it.
local function expect(pages: { [string]: string }, problems: number, flags: number, part: string?)
	local bad, late = HandoffRules.check(pages, NOW, exists)
	local all = {}
	for _, list in { bad, late } do
		for _, finding in list do
			table.insert(all, finding.text)
			assert(not part or string.find(finding.text, part, 1, true), finding.text)
		end
	end
	assert(#bad == problems and #late == flags, `{#bad} problems and {#late} flags: {table.concat(all, " / ")}`)
end

expect(handoff(), 0, 0)
-- Nobody answered for a day.
expect(handoff(request({ Asked = "2026-12-19 11:00 UTC" })), 0, 1, "D7 has waited for an answer for 25 hours")
-- An answer counts, but not forever.
local answered = { Asked = "2026-12-10 10:00 UTC", Reply = "It needs Danny.", Updated = "2026-12-18 12:00 UTC" }
answered.Status = "blocked"
expect(handoff(request(answered)), 0, 0)
answered.Status = "working"
expect(handoff(request(answered)), 0, 1, "D7 has been working without an update for 48 hours")
answered.Status = "done"
expect(handoff(request(answered)), 0, 1, "delete the request")
answered.Status, answered.Updated = "blocked", "2026-12-17 11:00 UTC"
expect(handoff(request(answered)), 0, 1, "still blocked")

-- Requests that nobody could track.
expect(handoff(request({ Owner = "" })), 1, 0, "Owner")
expect(handoff(request({ Owner = "someone" })), 1, 0, "Owner")
expect(handoff(request({ Status = "maybe" })), 1, 0, "Status")
expect(handoff(request({ Asked = "soon" })), 1, 0, "Asked")
expect(handoff(request({ Asked = "2027-12-20 10:00 UTC" })), 1, 0, "Asked")
expect(handoff(request({ Status = "done", Updated = "2026-12-20 10:00 UTC" })), 1, 0, "Reply")
expect(handoff(request({ Status = "done", Reply = "It works." })), 1, 0, "Updated")
expect(handoff(request({}, "# Test the lifts")), 1, 0, "title")
-- The number in the title is the one in the file name, so two requests can't share one.
expect(handoff(request({}, "# D8. Test the lifts")), 1, 0, "title")
local misnamed = handoff()
misnamed["docs/handoff/lifts.md"] = request({})
expect(misnamed, 1, 0, "file name")
local noNotes = handoff()
noNotes[DANNY] = nil
expect(noNotes, 1, 0, "missing")

-- Notes that nobody compared with the game for a day, and files that are gone.
expect(handoff(nil, nil, "2026-12-19 11:00 UTC"), 0, 1, "Nobody has checked")
expect(handoff(nil, nil, "never"), 1, 0, "Checked")
expect(handoff(nil, "See `src/server`, [the design](../DESIGN.md#movement) and [the rules](../../AGENTS.md)."), 0, 0)
expect(handoff(nil, "See [a page](https://example.com/handoff)."), 0, 0)
expect(handoff(nil, "See `src/client/FuseScreen.luau` and [old notes](OLD.md)."), 0, 2, "isn't in the repo")
expect(handoff(nil, "```text\n`src/gone.luau`\n```"), 0, 0)

-- The list shows what is open or blocked, and what changed in the last two days, with the newest request first.
local function isListed(changes: { [string]: string }): boolean
	return HandoffRules.isCurrent(HandoffRules.requests(handoff(request(changes)))[1], NOW)
end
assert(isListed({ Asked = "2026-12-01 10:00 UTC" }), "An open request is missing in the list")
assert(isListed({ Status = "blocked", Updated = "2026-12-01 10:00 UTC" }), "A blocked request is missing in the list")
assert(isListed({ Status = "done", Updated = "2026-12-18 13:00 UTC" }), "A new reply is missing in the list")
assert(not isListed({ Status = "working", Updated = "2026-12-18 11:00 UTC" }), "The list shows an old reply")
local two = handoff()
two["docs/handoff/J9.md"] = request({ Asked = "2026-12-20 11:00 UTC" }, "# J9. Set a price")
local listed = HandoffRules.requests(two)
assert(#listed == 2 and listed[1].id == "J9" and listed[1].title == "Set a price" and listed[2].id == "D7")

print("ok: unanswered, stalled, finished and unusable requests, unchecked notes, missing files and the list")
