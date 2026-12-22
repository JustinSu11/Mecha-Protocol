--!strict
-- Justin, 2026-12-21: the clone number is good, but it must not replace the player's name.
local PilotTagText = require("../src/shared/PilotTagText")

-- What a player reads, line by line, without the rich text marks.
local function lines(text: string): { string }
	return string.split((string.gsub(text, "<[^>]+>", "")), "\n")
end

local plain = lines(PilotTagText.write("Danny", 212, nil, nil))
assert(plain[1] == "Danny" and plain[2] == "Clone #212" and #plain == 2, "the name stands above the clone number")

local full = lines(PilotTagText.write("Danny", 212, "Yard Boss", "RUST"))
assert(full[1] == "Yard Boss", "the title has the top line")
assert(full[2] == "[RUST] Danny", "the clan tag stands in front of the name")
assert(full[3] == "Clone #212" and #full == 3, "the clone number has the last line")

local loading = lines(PilotTagText.write("Danny", nil, nil, nil))
assert(loading[1] == "Danny" and #loading == 1, "the name shows before the save has loaded")

-- From docs/screens/emotes: whoever looks for a squad shows their level and Power behind the clone number.
local looking = lines(PilotTagText.write("Moth", 204, nil, nil, "Level 17 · 3,340 Power"))
assert(looking[1] == "Moth" and looking[2] == "Clone #204 · Level 17 · 3,340 Power" and #looking == 2)

-- A name or clan tag can't slip in marks of its own.
local sneaky = PilotTagText.write("<b>A&B</b>", 1, nil, "<i>")
assert(string.find(sneaky, "&lt;b&gt;A&amp;B&lt;/b&gt;", 1, true), "a name is shown as it was typed")
assert(string.find(sneaky, "[&lt;i&gt;]", 1, true), "a clan tag is shown as it was typed")

-- Danny's agent measured a name of twenty W and the tag RUST in Studio, 2026-12-21: 378 pixels wide and 44 high with a
-- title and a clone number. A tag of four W is up to 30 pixels wider than RUST. None of it may be cut off.
assert(PilotTagText.WIDTH >= 378 + 30, "the longest name and tag fit on their line")
assert(PilotTagText.HEIGHT >= 44, "all three lines fit")
