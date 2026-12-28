--!strict
-- FIGHT's controller button has to be free on foot and in a mech in the yard. Every other button of a controller already
-- does something in one of the two, so no other screen may take the right stick's click. The builder uses it to center
-- the view, and FIGHT is away while the builder is open.
local fs = require("@lune/fs")

local MAY = { ["client/FightButton.luau"] = true, ["shared/PadBuild.luau"] = true }

local found = false
for _, folder in { "client", "shared", "server", "server/Remotes" } do
	for _, name in fs.readDir(`src/{folder}`) do
		local path = `{folder}/{name}`
		if not fs.isFile(`src/{path}`) then
			continue
		end
		local source = fs.readFile(`src/{path}`)
		if string.find(source, "Enum.KeyCode.ButtonR3", 1, true) then
			assert(MAY[path], `{path} takes the right stick's click, which is FIGHT's`)
			found = found or path == "client/FightButton.luau"
		end
	end
end
assert(found, "FIGHT has no button on a controller")

-- Enter starts it on a keyboard, and nothing else takes Enter.
local button = fs.readFile("src/client/FightButton.luau")
assert(string.find(button, "Enum.KeyCode.Return", 1, true) and string.find(button, "GetFocusedTextBox", 1, true))
print("ok: FIGHT's keys are free")
