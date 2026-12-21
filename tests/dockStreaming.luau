--!strict
-- The hangar docks animate on a normal start with streaming on. A playtest found them still: the client read each dock
-- once, a second after it arrived, and a Rig, MechSpot or clamp that streamed in later was never seen. It has to read a
-- dock again whenever more of it arrives, and only listen once per dock.
local fs = require("@lune/fs")

local source = fs.readFile("src/client/DockMotion.luau")
assert(string.find(source, "DescendantAdded:Connect(soon)", 1, true), "a dock isn't read again when its pieces arrive")
assert(not string.find(source, "task.delay(1, add", 1, true), "a dock is still read only once")
assert(string.find(source, "if watched[model] then", 1, true), "a dock can get more than one listener")
assert(string.find(source, "arriving:Disconnect()", 1, true), "a removed dock keeps its listener")
