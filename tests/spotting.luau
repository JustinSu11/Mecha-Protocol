-- Spots enemies with the real server code. Mechs and the world are stand-ins: every mech is a box, and there can be a wall.
-- The rules are the ones in docs/DESIGN.md, Friendly and hostile mechs: blue tags for the squad, red ones only for
-- enemies someone in the squad has spotted, for 15 seconds, and a wait of 5 seconds after a miss.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local now = 1000
local mechs: { any } = {}
-- A wall across the way at this Z, up to this height.
local wall: { z: number, top: number }? = nil
-- Everything else in the way: the ground, posts.
local solids: { { box: any, size: any } } = {}

-- How far along the line it enters the box, if it does.
local function enters(from: any, way: any, box: any, size: any): number?
	local start, along = box:PointToObjectSpace(from), box:VectorToObjectSpace(way)
	local first, last = 0, 1
	for _, axis in { "X", "Y", "Z" } do
		local half = size[axis] / 2
		if math.abs(along[axis]) < 1e-9 then
			if math.abs(start[axis]) > half then
				return nil
			end
		else
			local a, b = (-half - start[axis]) / along[axis], (half - start[axis]) / along[axis]
			first, last = math.max(first, math.min(a, b)), math.min(last, math.max(a, b))
		end
	end
	return if first <= last then first else nil
end

-- What the server's own loop runs on, for the test of one of its ticks at the end.
local players: { any } = {}
local ticks = 0
local loop: (() -> ())? = nil
local services = {
	PlayerRemoving = { Connect = function() end },
	GetPlayers = function()
		return players
	end,
}
local Spotting = luau.load(fs.readFile("src/shared/Spotting.luau"), { environment = { Vector3 = Vector3 } })()
local CameraFrame = require("../src/shared/CameraFrame")
local MechSize = require("../src/shared/MechSize")
local MechHealth = {
	mechs = function()
		return mechs
	end,
	enemiesOf = function(mech)
		local enemies = {}
		for _, other in mechs do
			local squad = other:GetAttribute("Squad")
			local isEnemy = other ~= mech and (squad == nil or squad ~= mech:GetAttribute("Squad"))
			if isEnemy and other:GetAttribute("Practice") == mech:GetAttribute("Practice") then
				table.insert(enemies, other)
			end
		end
		return enemies
	end,
}
local Spotters = luau.load(fs.readFile("src/server/Spotters.luau"), {
	environment = {
		game = {
			GetService = function()
				services.Shared = { CameraFrame = CameraFrame, MechSize = MechSize, Spotting = Spotting }
				return services
			end,
		},
		script = { Parent = { MechHealth = MechHealth } },
		Instance = {
			new = function()
				return { FireClient = function() end }
			end,
		},
		task = {
			spawn = function(run)
				loop = run
			end,
			wait = function()
				ticks -= 1
				if ticks < 0 then
					error("done")
				end
			end,
		},
		require = function(module)
			return module
		end,
		typeof = type,
		workspace = {
			GetServerTimeNow = function()
				return now
			end,
			Raycast = function(_, from, way, params)
				local best, hit = math.huge, nil
				for _, mech in mechs do
					local share = if table.find(params.FilterDescendantsInstances, mech)
						then nil
						else enters(from, way, mech:GetBoundingBox())
					if share and share < best then
						best = share
						hit = {
							IsDescendantOf = function(_, other)
								return other == mech
							end,
						}
					end
				end
				for _, solid in solids do
					local share = enters(from, way, solid.box, solid.size)
					if share and share < best then
						best = share
						hit = {
							IsDescendantOf = function()
								return false
							end,
						}
					end
				end
				if wall and (from.Z - wall.z) * (from.Z + way.Z - wall.z) < 0 then
					local share = (wall.z - from.Z) / way.Z
					if share < best and (from + way * share).Y < wall.top then
						best = share
						hit = {
							IsDescendantOf = function()
								return false
							end,
						}
					end
				end
				return if hit then { Instance = hit, Position = from + way * best } else nil
			end,
		},
		RaycastParams = {
			new = function()
				return {}
			end,
		},
		Enum = { RaycastFilterType = { Exclude = 1 } },
		Vector3 = Vector3,
	},
})()

local function add(name: string, squad: number?, at: any, size: any?): any
	local attributes: { [string]: any } = { Armed = true, Squad = squad, Pilot = `{name} the pilot`, PowerLeft = 0.68 }
	local mech: any = { Name = name, Parent = "Mechs", PrimaryPart = { Position = at } }
	function mech.GetAttribute(_, key: string)
		return attributes[key]
	end
	function mech.SetAttribute(_, key: string, value)
		attributes[key] = value
	end
	function mech.GetBoundingBox()
		return CFrame.new(mech.PrimaryPart.Position), size or Vector3.new(60, 100, 60)
	end
	table.insert(mechs, mech)
	return mech
end
-- What the pilot of a mech sees: the name of each mech with a tag, and "blue" or "red".
local function seenBy(mech: any): { [string]: string }
	local seen = {}
	for _, tag in Spotters.tagsFor(mech) do
		seen[tag.id] = if tag.isFriend then "blue" else "red"
	end
	return seen
end
local function count(list: { [string]: string }): number
	local total = 0
	for _ in list do
		total += 1
	end
	return total
end
-- Presses the key with the camera behind and above the mech, looking at a point.
local function press(mech: any, at: any)
	local from = mech.PrimaryPart.Position + Vector3.new(0, 90, 200)
	Spotters.use(mech, from, (at - from).Unit)
end
local function readyIn(mech: any): number
	return math.max(0, (mech:GetAttribute("SpotReadyAt") or 0) - now)
end

local me, mate = add("Me", 1, Vector3.new(0, 50, 0)), add("Mate", 1, Vector3.new(80, 50, 0))
local enemy, partner = add("Enemy", 2, Vector3.new(0, 50, -900)), add("Partner", 2, Vector3.new(400, 50, -900))
local body = enemy.PrimaryPart.Position

-- Squadmates always have a blue tag. An enemy has none until someone spots it.
assert(seenBy(me).Mate == "blue" and count(seenBy(me)) == 1, "Only the squadmate has a tag at first")

press(me, body)
assert(seenBy(me).Enemy == "red" and seenBy(mate).Enemy == "red", "The whole squad sees a spotted enemy")
assert(seenBy(me).Partner == nil, "The enemy beside it wasn't spotted")
assert(seenBy(partner).Me == nil and seenBy(partner).Mate == nil, "The enemies didn't spot anyone")
assert(seenBy(enemy).Partner == "blue", "They see each other as squadmates")
assert(readyIn(me) == 0, "A hit has no wait")
for _, tag in Spotters.tagsFor(me) do
	assert(tag.name == `{tag.id} the pilot` and tag.power == 0.68, "A tag shows the pilot's name and the Power")
	local top = tag.at + tag.over
	assert(math.abs(top.Y - 100) < 1e-3, `The tag of a mech 100 studs tall sits at {top.Y}`)
end

-- 15 seconds, and spotting it again starts them over.
now += 14.9
assert(seenBy(mate).Enemy == "red", "The tag was gone before 15 seconds")
press(mate, body)
now += 14.9
assert(seenBy(me).Enemy == "red", "Spotting it again has to start the time over")
now += 0.2
assert(seenBy(me).Enemy == nil, "The tag stayed longer than 15 seconds")

-- A press on nothing costs 5 seconds, in which even a good one does nothing.
press(me, Vector3.new(-900, 50, -900))
assert(math.abs(readyIn(me) - 5) < 1e-3, `A miss costs {readyIn(me)} seconds`)
now += 4.9
press(me, body)
assert(seenBy(me).Enemy == nil, "It worked during the wait")
now += 0.2
press(me, body)
assert(seenBy(me).Enemy == "red", "It didn't work after the wait")
now += 20

-- Just beside a mech still counts, and behind a wall doesn't, unless its top sticks out.
press(me, body + Vector3.new(45, 0, 0))
assert(seenBy(me).Enemy == "red", "The crosshair was just beside the mech")
now += 20
wall = { z = -500, top = 300 }
press(me, body)
assert(seenBy(me).Enemy == nil, "It was spotted through a wall")
now += 20
wall = { z = -850, top = 60 }
press(me, body + Vector3.new(0, 30, 0))
assert(seenBy(me).Enemy == "red", "Its top was in plain sight")
wall = { z = -500, top = 300 }
assert(seenBy(me).Enemy == "red", "A spotted enemy keeps its tag behind a wall, as in Robocraft")
wall = nil
now += 20

-- In a playtest, looking just below a standing mech only worked in 13 of 36 tries: the line went to where it touches the
-- ground, and the ground was in the way. Feet are never exactly on it, so here they are a little inside. Up to 2 degrees beside a mech counts on every side.
solids = { { box = CFrame.new(0, -49.9, 0), size = Vector3.new(1e5, 100, 1e5) } }
local eye = me.PrimaryPart.Position + Vector3.new(0, 90, 200)
for step = 1, 38 do
	local angle = math.rad(step * 0.05)
	for _, foot in { Vector3.new(0, -50, 30), Vector3.new(25, -50, 30), Vector3.new(0, 50, 30) } do
		local way = (body + foot - eye).Unit
		local side = way:Cross(Vector3.new(1, 0, 0)).Unit
		local down = if (side.Y < 0) == (foot.Y < 0) then side else -side
		Spotters.use(me, eye, (way * math.cos(angle) + down * math.sin(angle)).Unit)
		local where = if foot.Y < 0 then "below its feet" else "above its top"
		assert(seenBy(me).Enemy == "red", `It missed {step * 0.05} degrees {where}`)
		now += 20
	end
end
-- Nor does a thin post right under the crosshair hide it, seen in the same playtest. A wall as wide as the mech does.
solids = { { box = CFrame.new(0, 100, -500), size = Vector3.new(8, 300, 8) } }
press(me, body)
assert(seenBy(me).Enemy == "red", "A thin post hid the whole mech")
now += 20
solids = { { box = CFrame.new(0, 100, -800), size = Vector3.new(80, 300, 8) } }
press(me, body)
assert(seenBy(me).Enemy == nil, "It was spotted behind something as big as itself")
now += 20
solids = {}

-- A cloak hides a mech from spotting and takes its tag away, and it comes back if there is time left.
press(me, body)
enemy:SetAttribute("Cloaked", true)
assert(seenBy(me).Enemy == nil, "The tag gave a cloaked mech away")
now += 5
enemy:SetAttribute("Cloaked", nil)
assert(seenBy(me).Enemy == "red")
now += 20
enemy:SetAttribute("Cloaked", true)
press(me, body)
enemy:SetAttribute("Cloaked", nil)
assert(seenBy(me).Enemy == nil, "A cloaked mech was spotted")
now += 20

-- Huge and lopsided mechs count anywhere on them, not only near their middle.
local giant = add("Giant", 3, Vector3.new(-900, 165, -900), Vector3.new(330, 330, 330))
press(me, giant.PrimaryPart.Position + Vector3.new(150, 140, 0))
assert(seenBy(me).Giant == "red", "The corner of a huge mech wasn't enough")
now += 20

-- A mech of 33 cubes is 330 studs, and its pilot's camera zooms out with it, up to what src/shared/CameraFrame.luau
-- allows for it. A press from the default view, two heights of the mech away, spots like any other.
do
	local giantMe = add("Big", 4, Vector3.new(3000, 165, 0), Vector3.new(330, 330, 330))
	giantMe:SetAttribute("Size", 330)
	local prey = add("Prey", 5, Vector3.new(3000, 50, -1200))
	local around = giantMe.PrimaryPart.Position + Vector3.new(0, 165 + 0.17 * 660, 0)
	local camera = around + Vector3.new(0, math.sin(math.rad(12)), math.cos(math.rad(12))) * 660
	Spotters.use(giantMe, camera, (prey.PrimaryPart.Position - camera).Unit)
	assert(seenBy(giantMe).Prey == "red", "A 33-cube mech can't spot from its own camera")
	table.remove(mechs, table.find(mechs, giantMe) :: number)
	table.remove(mechs, table.find(mechs, prey) :: number)
	now += 20
end

-- Nobody spots from the hangar, from a camera far from their mech, or into another practice arena.
me:SetAttribute("Armed", nil)
press(me, body)
me:SetAttribute("Armed", true)
Spotters.use(me, body + Vector3.new(0, 0, 40), Vector3.new(0, 0, -1))
me:SetAttribute("Practice", "West")
press(me, body)
assert(count(seenBy(me)) == 0, "Someone in a practice arena sees tags of the match")
me:SetAttribute("Practice", nil)
assert(seenBy(me).Enemy == nil, "It was spotted from where nobody can")
now += 20

-- A device can lie about where its camera is. One behind a hill that the pilot hides behind finds nobody: from the mech,
-- the hill is in the way of that spot too. The real camera turns around a point up to 17% of its distance above the mech
-- and backs up to 320 studs away from it (src/shared/CameraFrame.luau), so it can stand behind a ridge and look over it.
local hill = { box = CFrame.new(0, 100, -300), size = Vector3.new(4000, 500, 40) }
solids = { hill }
local sneaky = Vector3.new(0, 120, -500)
Spotters.use(me, sneaky, (body - sneaky).Unit)
assert(seenBy(me).Enemy == nil, "A camera behind a hill, far from the mech, spotted an enemy")
sneaky = Vector3.new(0, 700, 100)
Spotters.use(me, sneaky, (body - sneaky).Unit)
assert(seenBy(me).Enemy == nil, "A camera high up, farther out than any zoom, looked over the hill")
-- Behind the mech, a ridge 145 studs high is 200 studs away. From the top of the mech (100) it hides the camera at 160.
solids = { { box = CFrame.new(0, 72.5, 200), size = Vector3.new(400, 145, 20) } }
local far = Vector3.new(0, 160, 320)
local pivot = Vector3.new(0, 150, 0)
Spotters.use(me, far, (pivot - far).Unit)
assert(seenBy(me).Enemy == "red", "The ridge behind the mech blinded its own camera")
now += 20
-- Under a low roof the camera itself can end up inside it. In a playtest a roof 70 studs above the mech's middle made 16
-- presses with the enemy under the crosshair do nothing at all.
solids = { { box = CFrame.new(0, 125, 0), size = Vector3.new(400, 10, 400) } }
for _, inside in { 121, 125, 129, 145 } do
	for _, back in { 60, 90, 180 } do
		local camera = Vector3.new(0, inside, back)
		Spotters.use(me, camera, (body - camera).Unit)
		assert(seenBy(me).Enemy == "red", `Nobody was spotted from {inside - 120} studs inside a roof, {back} behind`)
		now += 20
	end
end
-- And whoever finds nobody there hears so.
Spotters.use(me, Vector3.new(0, 125, 90), Vector3.new(-1, 0, 0))
assert(seenBy(me).Enemy == nil and readyIn(me) == 5, "A miss under a roof said nothing")
now += 20
solids = {}

-- In Solo everyone is alone. Mechs without a squad are too.
local loner, other = add("Loner", nil, Vector3.new(0, 50, 2000)), add("Other", nil, Vector3.new(0, 50, 1200))
assert(count(seenBy(loner)) == 0, "Two mechs without a squad aren't squadmates")
press(loner, other.PrimaryPart.Position)
assert(seenBy(loner).Other == "red" and seenBy(other).Loner == nil and seenBy(me).Other == nil)
-- A mech that is gone has no tag.
other.Parent = nil
assert(seenBy(loner).Other == nil, "A destroyed mech still has a tag")
-- A full server: every pilot sees every other mech's tag. Reading a mech's box goes through all of its parts, so a tick
-- reads each mech's box once, however many pilots see it, and the next tick reads it again.
table.clear(mechs)
local reads = 0
for number = 1, 32 do
	local mech = add(tostring(number), 1, Vector3.new(number * 100, 50, 0))
	local box = mech.GetBoundingBox
	function mech.GetBoundingBox()
		reads += 1
		return box()
	end
	table.insert(players, { UserId = number, mech = mech, GetAttribute = function() end })
end
Spotters.start(function(player: any)
	return player.mech
end)
ticks = 2
pcall(assert(loop, "The tags have no loop"))
assert(reads == 2 * 32, `Two ticks read a mech's box {reads} times`)
print("ok: spotting and tags")
