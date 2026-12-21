--!strict
-- A player who switches to touch while piloting gets every pilot button. In a playtest, switching from desktop to phone
-- in a mech showed only Jump, because Roblox only makes an action's touch button when it is bound on touch. Every
-- action with a pilot button binds through TouchButtons.bind, which binds them again when the input changes.
local fs = require("@lune/fs")

local touch = fs.readFile("src/client/TouchButtons.luau")
local follows = 'GetPropertyChangedSignal("PreferredInput"):Connect(bindAgain)'
assert(string.find(touch, follows, 1, true), "the buttons aren't bound again when the input changes")

local sources = fs.readFile("src/client/Pilot.luau") .. fs.readFile("src/client/Trigger.luau")
for _, name in { "Repair", "Skate", "Ability", "Boost", "Sink", "Fire" } do
	assert(string.find(sources, `TouchButtons.bind("{name}"`, 1, true), `{name} doesn't come back after a switch`)
	assert(not string.find(sources, `BindAction("{name}"`, 1, true), `{name} is bound without TouchButtons`)
end
