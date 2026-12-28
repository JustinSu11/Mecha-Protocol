-- Uses abilities with the real server code. Mechs and the world are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Ability = require("../src/shared/Ability")
local MechSize = require("../src/shared/MechSize")
local Parts = require("../src/shared/Parts")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local now = 100
-- How far away the next wall is, and how far the practice arena goes on, if there is one.
local wall: number? = nil
local edge = math.huge
local enemies: { any } = {}
-- How much the ground in front rises for each stud, and whether the mech's body already touches it.
local hill: number? = nil
local touches = false
-- What a line or a block that starts 30 studs above the ground runs into.
local function meets(path: any): any
	if wall then
		return if wall <= path.Magnitude then { Distance = wall, Normal = Vector3.new(0, 0, 1) } else nil
	elseif hill then
		local flat = math.sqrt(path.X ^ 2 + path.Z ^ 2)
		local closing = hill - path.Y / flat
		if closing * flat > 30 then
			local normal = Vector3.new(0, 1, hill).Unit
			return { Distance = 30 / closing / flat * path.Magnitude, Normal = normal }
		end
	end
	return nil
end

local Abilities = luau.load(fs.readFile("src/server/Abilities.luau"), {
	environment = {
		game = {
			GetService = function()
				return { Shared = { Ability = Ability, MechSize = MechSize, Parts = Parts } }
			end,
		},
		script = {
			Parent = {
				-- tests/cloaking.luau runs the real one.
				Cloaking = {
					isOn = function()
						return false
					end,
				},
				MechHealth = {
					enemiesOf = function()
						return enemies
					end,
					-- tests/yard.luau tries who may hurt whom.
					mayHurt = function()
						return true
					end,
				},
				MoveGuard = { pause = function() end, watch = function() end },
				Practice = {
					limit = function(_, _, path)
						return if path.Magnitude > edge then path.Unit * edge else path
					end,
				},
			},
		},
		require = function(module)
			return module
		end,
		typeof = type,
		workspace = {
			GetServerTimeNow = function()
				return now
			end,
			Blockcast = function(_, _, _, path)
				return if touches then nil else meets(path)
			end,
			Raycast = function(_, _, path)
				return meets(path)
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

local function mechWith(id: string): any
	local attributes: { [string]: any } = { Armed = true }
	local mech: any = { pivot = CFrame.new(0, 50, 0) }
	mech.PrimaryPart = { CFrame = mech.pivot, Position = mech.pivot.Position }
	function mech.GetChildren()
		return { { Name = id } }
	end
	function mech.GetAttribute(_, name: string)
		return attributes[name]
	end
	function mech.SetAttribute(_, name: string, value)
		attributes[name] = value
	end
	function mech.GetPivot()
		return mech.pivot
	end
	function mech.GetBoundingBox()
		return mech.pivot, Vector3.new(40, 100, 40)
	end
	function mech.PivotTo(_, to)
		mech.pivot = to
	end
	return mech
end

-- Two enemies with EMPs hit the same mech. The longer one counts, whichever comes last.
local long, short = Parts.list.SalvageEmp.ability, Parts.list.StreetEmp.ability
assert(long and short and long.lasts and short.lasts and long.lasts > short.lasts + 0.5)
local target = mechWith("JunkFrame")
enemies = { target }
Abilities.use(mechWith("SalvageEmp"))
local ends = now + long.lasts
assert(target:GetAttribute("JammedUntil") == ends)
now += 0.5
Abilities.use(mechWith("StreetEmp"))
assert(target:GetAttribute("JammedUntil") == ends, "A short EMP ended a longer one early")
now = ends + 1
Abilities.use(mechWith("StreetEmp"))
assert(target:GetAttribute("JammedUntil") == now + short.lasts, "An EMP that is over still counted")

-- Two of the biggest mechs, 330 studs, stand side by side with their middles 340 apart. An EMP reaches 80 studs from the side
-- of a 120-stud mech to the side of another, and as far between these.
for _, apart in { 340, 420 } do
	local giant, other = mechWith("JunkEmp"), mechWith("JunkFrame")
	giant:SetAttribute("Size", 330)
	other:SetAttribute("Size", 330)
	other.pivot = CFrame.new(apart, 50, 0)
	enemies = { other }
	Abilities.use(giant)
	assert((other:GetAttribute("JammedUntil") ~= nil) == (apart == 340), `An EMP between giants {apart} studs apart`)
end
enemies = { target }

-- A blink that can go somewhere uses the ability up.
local blinker = mechWith("JunkBlink")
-- Every device draws a line from where it left, and may see it arrive first. So the place is there before the count.
local setAttribute = blinker.SetAttribute
local leftFrom: any = nil
function blinker.SetAttribute(self, name: string, value)
	setAttribute(self, name, value)
	if name == "AbilityUses" then
		leftFrom = self:GetAttribute("BlinkFrom")
	end
end
Abilities.use(blinker)
assert(leftFrom and leftFrom.Position == Vector3.new(0, 50, 0), "A blink doesn't say where it left")
assert(math.abs(blinker.pivot.Position.Z + 150) < 1e-3 and blinker:GetAttribute("AbilityReadyAt") == now + 26)
Abilities.use(blinker)
assert(math.abs(blinker.pivot.Position.Z + 150) < 1e-3, "It blinked again before it was ready")
-- One that can't, at the edge of a practice arena or right at a wall, doesn't.
for _, stop in { "edge", "wall" } do
	edge, wall = if stop == "edge" then 0 else math.huge, if stop == "wall" then 2 else nil
	local stuck = mechWith("JunkBlink")
	Abilities.use(stuck)
	assert(stuck.pivot.Position.Z == 0)
	assert(not stuck:GetAttribute("AbilityReadyAt"), `A blink that went nowhere at the {stop} used up the ability`)
end
-- Exactly one stud of room is enough, also when Roblox rounds it down a little. These two grades did.
wall = nil
for _, id in { "JunkBlink", "SiegeBlink", "ExtinctionBlink" } do
	for room, moves in { [0.999] = false, [0.999999940395] = true, [1.001] = true } do
		edge = room
		local close = mechWith(id)
		Abilities.use(close)
		assert((close:GetAttribute("AbilityReadyAt") ~= nil) == moves, `{id} with {room} studs of room`)
	end
end
-- A blink goes its 150 studs up a slope too, along the ground, also when a wide mech already touches it.
edge = math.huge
for _, angle in { 8, 27, 44 } do
	for _, isWide in { false, true } do
		hill, touches = math.tan(math.rad(angle)), isWide
		local climber = mechWith("JunkBlink")
		Abilities.use(climber)
		local moved = climber.pivot.Position - Vector3.new(0, 50, 0)
		assert(math.abs(moved.Magnitude - 150) < 1e-2, `A blink up {angle} degrees went {moved.Magnitude} studs`)
		assert(moved.Y >= -moved.Z * hill - 30, `A blink up {angle} degrees ended inside the hill`)
	end
end
-- A cliff is a wall: it stops short of it and never goes up.
hill, touches = math.tan(math.rad(70)), false
local halted = mechWith("JunkBlink")
Abilities.use(halted)
assert(halted.pivot.Position.Y == 50 and halted.pivot.Position.Z > -30 / hill, "A blink went up a cliff")
hill = nil
print("ok: the longer EMP counts, and a blink without room stays ready")
