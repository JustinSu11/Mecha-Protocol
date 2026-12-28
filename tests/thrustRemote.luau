-- What a player's mech shows of its thrusters: only real sides get through, and a cheater can't make them flicker.
local roblox = require("@lune/roblox")
local StandIns = require("./lib/standIns")

local Vector3 = roblox.Vector3
local world = StandIns.server({})
local shown: { [string]: any } = {}
local mech = {
	SetAttribute = function(_, name: string, value: any)
		shown[name] = value
	end,
}
world.load("server/Remotes/Thrust").start(function()
	return mech
end)
local player = world.join(1)

local function tell(way: any)
	for _, handler in world.made.Thrust.OnServerEvent.handlers do
		handler(player, way)
	end
end

local AHEAD, OUT = Vector3.new(0, 0, -1), Vector3.zero
tell(AHEAD)
assert(shown.Thrusting == AHEAD and shown.Lifting == nil, "The thrusters that push ahead don't show")
tell(Vector3.new(1, 1, 0))
assert(
	shown.Thrusting == Vector3.new(1, 0, 0) and shown.Lifting == true,
	"Pushing to the right while it lifts doesn't show"
)
tell(Vector3.new(0, 1, 0))
assert(shown.Thrusting == nil and shown.Lifting == true, "Lifting alone also shows the ones that push along")
tell(OUT)
assert(shown.Thrusting == nil and shown.Lifting == nil, "They don't go out")

local nan, inf = 0 / 0, math.huge
for _, bad in
	{ Vector3.new(nan, 0, 0), Vector3.new(0, 0, inf), Vector3.new(0, 0, -0.5), Vector3.new(2, 0, 0), "x", 1, true, {} }
do
	world.now += 1
	tell(bad)
	assert(shown.Thrusting == nil and shown.Lifting == nil, `{bad} got through`)
end
tell(nil)
assert(shown.Thrusting == nil, "Nothing at all got through")

-- Changes beyond the limit are ignored, but they can always go out.
world.now += 1
local changes = 0
for index = 1, 500 do
	local before = shown.Thrusting
	tell(if index % 2 == 1 then AHEAD else Vector3.new(0, 0, 1))
	changes += if shown.Thrusting ~= before then 1 else 0
end
assert(changes <= 25, `{changes} changes in one moment got through`)
tell(OUT)
assert(shown.Thrusting == nil, "They stay lit after too many changes")
world.now += 1
tell(AHEAD)
assert(shown.Thrusting == AHEAD, "They stay out after too many changes a second ago")
print("ok: the Thrust remote")
