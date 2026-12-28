-- The safe ground shrinks in the last two minutes of a fight (docs/DESIGN.md, "The arena closes in"). The numbers here
-- are the design's: it shows with 120 seconds left, moves from 105 to 15, ends at 700 studs, and the edge never moves
-- faster than 80% of the slowest fighter's walking speed, or 20 studs a second if that is more.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local ArenaClose = require("../src/shared/ArenaClose")

local Vector3, CFrame = roblox.Vector3, roblox.CFrame

local ARENA = { middle = { x = 0, z = 0 }, radius = 8000 }
local state = 20261224
local function random(low: number, high: number): number
	state = state * 48271 % 2147483647
	return low + (high - low) * (state / 2147483647)
end
local function distance(a: any, b: any): number
	return math.sqrt((a.x - b.x) ^ 2 + (a.z - b.z) ^ 2)
end
local function near(a: number, b: number, within: number?): boolean
	return math.abs(a - b) <= (within or 1)
end

-- Whatever the places, the circle does what the design says.
local function holds(positions: { any }, slowest: number, bounds: any, label: string): any
	local plan = ArenaClose.plan(positions, slowest, bounds)
	local farthest, far = 0, positions[1]
	for _, at in positions do
		local out = distance(plan.middle, at)
		if out > farthest then
			farthest, far = out, at
		end
	end
	-- Nobody is outside when it shows, nor while it stands still.
	for _, left in { 120, 110, 105 } do
		assert(
			farthest <= ArenaClose.radius(plan, left) - 200 + 1e-6,
			`{label}: someone is close to the edge at {left}`
		)
	end
	assert(plan.final >= 700 and plan.final <= plan.start, `{label}: from {plan.start} to {plan.final}`)
	-- The final circle is inside the arena.
	assert(distance(plan.middle, bounds.middle) + plan.final <= bounds.radius + 1, `{label}: it ends outside`)
	local pace = math.max(slowest * 0.8, 20)
	local last = ArenaClose.radius(plan, 120)
	for left = 119, 0, -1 do
		local now = ArenaClose.radius(plan, left)
		assert(now <= last + 1e-6 and last - now <= pace + 1e-6, `{label}: the edge moved {last - now} in a second`)
		if left < 105 and left >= 15 then
			assert(near(last - now, (plan.start - plan.final) / 90, 1e-6), `{label}: the edge changes its speed`)
		end
		last = now
	end
	assert(ArenaClose.radius(plan, 15) == plan.final and ArenaClose.radius(plan, 0) == plan.final, label)
	-- The slowest mech walks straight to the middle from the farthest place once the circle moves, and is never caught.
	local speed = math.max(slowest, 25)
	for left = 105, 0, -1 do
		local out = math.max(distance(plan.middle, far) - speed * (105 - left), 0)
		assert(out <= ArenaClose.radius(plan, left), `{label}: caught with {left} seconds left`)
	end
	return plan
end

-- Two mechs at opposite ends: the middle is between them.
local two = holds({ { x = -1500, z = 0 }, { x = 1500, z = 0 } }, 60, ARENA, "two")
assert(near(two.middle.x, 0) and near(two.middle.z, 0) and near(two.start, 1700) and near(two.final, 700), "two")
-- A slow one keeps the circle large: the edge covers 90 seconds at 80% of 25 studs.
local slow = holds({ { x = -5000, z = 0 }, { x = 5000, z = 0 } }, 25, ARENA, "slow")
assert(near(slow.start, 5200) and near(slow.final, 5200 - 20 * 90), `It ends at {slow.final}`)
-- The middle of the smallest circle that holds them all, not their average.
local many = holds(
	{ { x = -900, z = 0 }, { x = 900, z = 0 }, { x = 880, z = 20 }, { x = 870, z = -20 }, { x = 0, z = 300 } },
	60,
	ARENA,
	"many"
)
assert(near(many.middle.x, 0) and near(many.middle.z, 0), `The middle is at {many.middle.x}, {many.middle.z}`)
-- All in one place: the circle is never smaller than 700.
local one = holds({ { x = 100, z = 100 } }, 60, ARENA, "one")
assert(one.start == 700 and one.final == 700, "one")
-- Near the arena's edge, the middle moves in until the final circle fits.
local edge = holds({ { x = 7900, z = 0 }, { x = 7700, z = 200 } }, 60, ARENA, "edge")
assert(near(edge.middle.x, 7300, 2), `The middle is at {edge.middle.x}`)
-- The arena's middle can be anywhere.
holds(
	{ { x = 24000, z = -900 }, { x = 17000, z = 500 } },
	45,
	{ middle = { x = 20000, z = 0 }, radius = 8000 },
	"moved"
)
-- Speed 0, such as with every movement part gone.
holds({ { x = -7000, z = 0 }, { x = 7000, z = 100 } }, 0, ARENA, "stuck")
for round = 1, 300 do
	local positions = {}
	for _ = 1, math.floor(random(1, 33)) do
		local angle, out = random(0, 2 * math.pi), 8000 * math.sqrt(random(0, 1))
		table.insert(positions, { x = math.cos(angle) * out, z = math.sin(angle) * out })
	end
	local plan = holds(positions, random(0, 110), ARENA, `round {round}`)
	-- No circle around another middle is smaller than the one it starts from.
	local far = 0
	for _, at in positions do
		far = math.max(far, distance(plan.middle, at))
	end
	assert(far >= 0 and plan.start >= math.max(far + 200, 700) - 1e-6, `round {round}`)
end

-- The server side, with stand-ins for Roblox and the damage.
local function thing(extra: any?): any
	local values: { [string]: any } = {}
	local value = extra or {}
	value.SetAttribute = function(_, key, new)
		values[key] = new
	end
	value.GetAttribute = function(_, key)
		return values[key]
	end
	return value
end
local worn: { [any]: number } = {}
local modules = {
	ArenaClose = ArenaClose,
	MechHealth = {
		wear = function(mech, share)
			worn[mech] = (worn[mech] or 0) + share
		end,
	},
}
local Storm = luau.load(fs.readFile("src/server/ArenaStorm.luau"), {
	environment = {
		game = {
			GetService = function()
				return { Shared = modules }
			end,
		},
		script = { Parent = modules },
		require = function(module)
			return module
		end,
		workspace = {
			GetServerTimeNow = function()
				return 5000
			end,
		},
		Vector3 = Vector3,
		typeof = roblox.typeof or typeof,
	},
})()

local function mechAt(x: number, z: number, height: number?): any
	local mech = thing()
	mech.at = Vector3.new(x, height or 0, z)
	mech.GetBoundingBox = function(self)
		return CFrame.new(self.at)
	end
	mech:SetAttribute("Speed", 60)
	return mech
end
local arena = thing()
local yard = thing({
	FindFirstChild = function()
		return arena
	end,
	GetPivot = function()
		return CFrame.new(100, 0, 100)
	end,
})
yard:SetAttribute("ArenaApothem", 8000)
local published = thing()
local function fight(from: number, to: number, squads: number, hasPlayers: boolean, mechs: { any })
	for quarter = from * 4, to * 4, -1 do
		Storm.step(quarter / 4, 0.25, squads, hasPlayers, mechs)
	end
end

-- Without a marked middle, the yard's pivot is the arena's middle.
local a, b, flyer = mechAt(-1400, 100), mechAt(1600, 100), mechAt(100, 100, 3000)
Storm.start(yard, published)
fight(360, 121, 2, true, { a, b, flyer })
assert(published:GetAttribute("CloseMiddle") == nil, "Nothing shows before the last two minutes")
fight(120, 105, 2, true, { a, b, flyer })
assert(published:GetAttribute("CloseMiddle") == Vector3.new(100, 0, 100), "The middle is between them")
assert(published:GetAttribute("CloseStart") == 1700 and published:GetAttribute("CloseFinal") == 700)
assert(published:GetAttribute("CloseRadius") == 1700)
assert(published:GetAttribute("CloseMovesAt") == 5000 + 120 - 105, "It moves 15 seconds after it shows")
assert(not worn[a] and not worn[b], "Nobody is outside at first")
-- The edge passes `a`, which is 1500 out: 1000 studs in 90 seconds, so 200 studs after 18. `b` walks in, and a flyer
-- counts by where it is over the ground.
b.at = Vector3.new(100, 0, 100)
fight(105, 87, 2, true, { a, b, flyer })
assert(a:GetAttribute("Outside") == nil)
fight(86.75, 77, 2, true, { a, b, flyer })
assert(a:GetAttribute("Outside") == true and b:GetAttribute("Outside") == nil and not worn[b] and not worn[flyer])
assert(near(worn[a], 0.2, 1e-6), `2% a second for 10 seconds outside, not {worn[a]}`)
local back = Storm.way(a, false)
assert(back == Vector3.new(100, 0, 100), "A bot outside walks to the middle")
assert(Storm.way(b, false) == nil)
-- Just inside the edge, a bot that was on its way goes on, and another one stays where it is.
local edgeAt = published:GetAttribute("CloseRadius")
local inner = mechAt(100 + edgeAt - 40, 100)
assert(Storm.way(inner, false) == nil and Storm.way(inner, true) ~= nil)
-- Back inside, the drain stops.
a.at = Vector3.new(100, 0, 100)
fight(76.75, 70, 2, true, { a, b, flyer })
assert(a:GetAttribute("Outside") == nil and near(worn[a], 0.2, 1e-6))
Storm.stop()
assert(published:GetAttribute("CloseMiddle") == nil and published:GetAttribute("CloseRadius") == nil)
a.at = Vector3.new(9000, 0, 0)
assert(Storm.way(a, false) == nil, "No circle is left")

-- A lone squad, or only bots, never see it. Nor does a match that lost its second squad before the last two minutes.
for _, case in { { 1, true }, { 2, false } } do
	Storm.start(yard, published)
	fight(120, 60, case[1], case[2], { mechAt(-3000, 0), mechAt(3000, 0) })
	assert(published:GetAttribute("CloseMiddle") == nil, `{case[1]} squads, players: {case[2]}`)
end

-- A marked middle counts, read at the start of each fight.
arena:SetAttribute("Middle", Vector3.new(20000, 50, 0))
Storm.start(yard, published)
fight(120, 119, 2, true, { mechAt(19000, 0), mechAt(21000, 0) })
assert(published:GetAttribute("CloseMiddle") == Vector3.new(20000, 50, 0))

-- An admin ends the fight: the time left jumps to 0. The circle is at its final size and a stop clears everything.
local far = mechAt(21500, 0)
Storm.start(yard, published)
worn = {}
Storm.step(100, 0.25, 2, true, { far, mechAt(19000, 0) })
Storm.step(0, 0.25, 2, true, { far, mechAt(19000, 0) })
assert(published:GetAttribute("CloseRadius") == published:GetAttribute("CloseFinal") and not worn[far])
Storm.stop()

-- A screen works the radius out from the published plan and the server's time the circle starts to move: it stands for
-- 15 seconds, then moves for 90.
local drawn = { middle = { x = 0, z = 0 }, start = 1600, final = 700 }
assert(ArenaClose.radiusAt(drawn, 1000, 985) == 1600 and ArenaClose.radiusAt(drawn, 1000, 1000) == 1600)
assert(near(ArenaClose.radiusAt(drawn, 1000, 1045), 1150, 1e-6))
assert(ArenaClose.radiusAt(drawn, 1000, 1090) == 700 and ArenaClose.radiusAt(drawn, 1000, 2000) == 700)

-- The arrow: degrees to turn right from where the camera looks, toward the middle. A camera that looks along -Z has
-- +X at its right.
local home = { x = 0, z = 0 }
local function turn(x: number, z: number, lookX: number, lookZ: number): number
	return ArenaClose.bearing({ x = x, z = z }, home, lookX, lookZ)
end
assert(near(turn(0, 900, 0, -1), 0), "straight ahead")
assert(near(math.abs(turn(0, -900, 0, -1)), 180), "behind")
assert(near(turn(-900, 0, 0, -1), 90), "to the right")
assert(near(turn(900, 0, 0, -1), -90), "to the left")
assert(near(turn(0, 900, 1, 0), -90), "it turns with the camera")
-- A camera that looks down gives a shorter line over the ground, which points the same way.
assert(near(turn(-900, 0, 0, -0.2), 90))

-- The words, with the design's frames: 10 seconds left to stand still, 210 studs inside, 90 outside.
assert(ArenaClose.warning(1000, 990) == "The arena closes in 0:10")
assert(ArenaClose.warning(1000, 985.2) == "The arena closes in 0:15")
-- Once it moves, the warning goes.
assert(ArenaClose.warning(1000, 1000) == nil and ArenaClose.warning(1000, 1050) == nil)
assert(ArenaClose.insideWords(212) == "You are inside, 210 studs from the edge")
assert(ArenaClose.outsideWords(88) == "Outside: get back in, 90 studs")
-- Never "0 studs" to someone who is outside.
assert(ArenaClose.outsideWords(0.5) == "Outside: get back in, 10 studs")
assert(ArenaClose.OUTSIDE_COSTS == "You lose 2% health a second and can't repair")

-- Where the warning stands on the screen: in the middle, aside when the weapons are there, or else below
-- them. It never covers any of it.
local weapons = { left = 420, right = 640, top = 0, bottom = 80 }
local lines = { left = 8, right = 130, top = 0, bottom = 90 }
local x, y = ArenaClose.place(800, 200, 50, 20, {}, 4)
assert(x == 300 and y == 20)
x, y = ArenaClose.place(800, 260, 50, 20, { weapons, lines }, 4)
assert(x >= 134 and x + 260 <= 416 and y == 20, "between the lines and the weapons")
x, y = ArenaClose.place(800, 320, 50, 20, { weapons, lines }, 4)
assert(x == 240 and y >= 80, "no room beside the weapons, so below them, still right of the lines")

-- A Galaxy A06 on its side is 715 wide. In a preview at its real size on 2026-12-24 the plate lay on the crosshair, and
-- outside it covered the Power. Now it takes the room between the lines and the weapons, or stands left of the crosshair.
local small = {
	{ left = 10, right = 146, top = 5, bottom = 77 },
	{ left = 343, right = 589, top = 4, bottom = 67 },
	{ left = 462, right = 510, top = 142, bottom = 190 },
	{ left = 317, right = 429, top = 67, bottom = 139 },
}
assert(ArenaClose.room(715, 84, -20, small, 4) == 343 - 146 - 2 * 4)
x, y = ArenaClose.place(715, 189, 84, -20, small, 4)
assert(x == 150 and y == -20, "the plate leaves the room at the top")
x, y = ArenaClose.place(715, 237, 84, -20, small, 4)
assert(x + 237 <= 317 and y + 84 < 190, `a wide plate covers the crosshair or the Power: {x}, {y}`)

-- Knocked over outside the arena with six kinds of weapons on the same phone, the plate lay on KNOCKED OVER and GET UP (Studio,
-- 2026-12-27). It stands left of them now, still above the Power.
local fallen = { left = 270, right = 434, top = 76, bottom = 164 }
small[2] = { left = 146, right = 589, top = 4, bottom = 67 }
table.insert(small, ArenaClose.leftOf(fallen, 715))
x, y = ArenaClose.place(715, 237, 84, -20, small, 4)
assert(x >= 0 and x + 237 <= fallen.left and y >= 67 and y + 84 < 190, `the plate covers KNOCKED OVER: {x}, {y}`)

print("ok: the circle starts around everyone, never outruns them, stays in the arena and drains whoever is outside")
