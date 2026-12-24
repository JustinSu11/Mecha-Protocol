-- What a player's device shows of a cloaked mech, with the real client code of `Cloaks` and `AbilityEffects`. Mechs,
-- the camera and the frames are stand-ins. The numbers are those of docs/DESIGN.md.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local function signal(): any
	local runs: { (...any) -> () } = {}
	return {
		Connect = function(_, run)
			table.insert(runs, run)
			return {
				Disconnect = function()
					local at = table.find(runs, run)
					if at then
						table.remove(runs, at)
					end
				end,
			}
		end,
		fire = function(...)
			for _, run in table.clone(runs) do
				run(...)
			end
		end,
		count = function()
			return #runs
		end,
	}
end

local clock, writes = 0, 0
local deferred: { () -> () } = {}
-- `on` is the part that it sits on, if any.
local function part(on: any?): any
	local values: { [string]: any } = { LocalTransparencyModifier = 0 }
	local made = setmetatable({}, {
		__index = function(_, name)
			return values[name]
		end,
		__newindex = function(_, name, value)
			writes += 1
			values[name] = value
		end,
	}) :: any
	rawset(made, "IsA", function(_, class)
		return class == "BasePart"
	end)
	rawset(made, "FindFirstAncestorWhichIsA", function()
		return on
	end)
	return made
end

local function mechNamed(name: string, z: number): any
	local attributes: { [string]: any } = { Armed = true }
	local changed: { [string]: any } = {}
	local mech: any = { Name = name, Parent = "Mechs", parts = { part(), part() } }
	for _, each in mech.parts do
		rawset(each, "Parent", mech)
	end
	mech.PrimaryPart = { Position = Vector3.new(0, 50, z) }
	mech.DescendantAdded, mech.DescendantRemoving = signal(), signal()
	mech.ChildAdded, mech.ChildRemoved = signal(), signal()
	function mech.IsA(_, class)
		return class == "Model"
	end
	function mech.GetDescendants()
		return table.clone(mech.parts)
	end
	function mech.GetChildren()
		return table.clone(mech.parts)
	end
	function mech.GetPivot()
		return CFrame.new(mech.PrimaryPart.Position)
	end
	function mech.GetBoundingBox()
		return mech:GetPivot(), Vector3.new(40, 80, 40)
	end
	function mech.GetAttribute(_, key)
		return attributes[key]
	end
	function mech.GetAttributeChangedSignal(_, key)
		changed[key] = changed[key] or signal()
		return changed[key]
	end
	function mech.SetAttribute(_, key, value)
		if attributes[key] ~= value then
			attributes[key] = value
			if changed[key] then
				changed[key].fire()
			end
		end
	end
	return mech
end

local folder: any = { list = {}, ChildAdded = signal(), ChildRemoved = signal() }
function folder.GetChildren()
	return table.clone(folder.list)
end
function folder.FindFirstChild(_, name)
	for _, mech in folder.list do
		if mech.Name == name then
			return mech
		end
	end
	return nil
end
local function add(mech)
	table.insert(folder.list, mech)
	folder.ChildAdded.fire(mech)
end
local function remove(mech)
	table.remove(folder.list, table.find(folder.list, mech))
	folder.ChildRemoved.fire(mech)
end

local preRender = signal()
local camera = { CFrame = CFrame.new(0, 50, 5000) }
local played: { { name: string, scale: number? } } = {}
local heard: { string } = {}
local services: { [string]: any } = {
	Players = { LocalPlayer = { UserId = 7 } },
	RunService = { PreRender = preRender },
}
local function load(name: string, modules: { [string]: any }): any
	return luau.load(fs.readFile(`src/client/{name}.luau`), {
		debugName = name,
		environment = setmetatable({
			game = {
				GetService = function(_, service)
					return services[service]
						or {
							WaitForChild = function()
								return {
									WaitForChild = function(_, other)
										return other
									end,
								}
							end,
						}
				end,
			},
			script = {
				Parent = {
					WaitForChild = function(_, other)
						return other
					end,
				},
			},
			require = function(module)
				return modules[module] or {}
			end,
			workspace = {
				CurrentCamera = camera,
				ChildAdded = signal(),
				WaitForChild = function(_, what)
					return if what == "Mechs" then folder else { ChildAdded = signal() }
				end,
				GetServerTimeNow = function()
					return clock
				end,
			},
			os = {
				clock = function()
					return clock
				end,
			},
			typeof = type,
			Vector3 = Vector3,
			CFrame = CFrame,
			Random = {
				new = function()
					return {}
				end,
			},
			task = {
				defer = function(run)
					table.insert(deferred, run)
				end,
				-- The effects' own loop over jammed mechs stops here.
				wait = function()
					error("stop")
				end,
				delay = function() end,
			},
		}, { __index = getfenv() }),
	})()
end

local EachChild = load("EachChild", {})
local Cloaks = load("Cloaks", { EachChild = EachChild })
local Effects = load("AbilityEffects", {
	Ability = require("../src/shared/Ability"),
	Parts = require("../src/shared/Parts"),
	Bursts = {
		play = function(name, _, scale)
			table.insert(played, { name = name, scale = scale })
		end,
	},
	GameSounds = {
		play = function(name)
			table.insert(heard, name)
		end,
	},
})

local own, other = mechNamed("7", 0), mechNamed("8", -600)
folder.list = { own, other }
Cloaks.start()
pcall(Effects.start)

local FRAME = 1 / 60
local function wait(seconds: number)
	for _ = 1, math.floor(seconds / FRAME + 0.5) do
		clock += FRAME
		preRender.fire(FRAME)
		for _, run in table.clone(deferred) do
			table.remove(deferred, 1)
			run()
		end
	end
end
local function shown(mech): number
	local share = mech.parts[1].LocalTransparencyModifier
	for _, each in mech.parts do
		assert(math.abs(each.LocalTransparencyModifier - share) < 1e-9, "The parts of a mech differ")
	end
	return share
end
local function cloak(mech, seen: number?)
	mech:SetAttribute("CloakSeen", seen)
	mech:SetAttribute("Cloaked", true)
end
local function uncloak(mech)
	mech:SetAttribute("Cloaked", nil)
	mech:SetAttribute("CloakSeen", nil)
end

-- Nothing is written while nobody is cloaked.
wait(1)
assert(writes == 0, `{writes} writes without a cloak`)

-- What arrives on a part is as see-through as that part, cloak or not: a finer mesh on a gun that is faded in front of the
-- crosshair must not bring the gun back into view.
local faded = part()
other.DescendantAdded.fire(faded)
assert(faded.LocalTransparencyModifier == 0, "A part that arrives on a mech without a cloak is hidden")
faded.LocalTransparencyModifier = 1
local onHidden = part(faded)
other.DescendantAdded.fire(onHidden)
assert(onHidden.LocalTransparencyModifier == 1, "A finer mesh shows on a part that is hidden")
writes = 0

-- From afar another mech is gone, faded in 0.25 s and not at once. The own mech stays see-through.
cloak(other, 200)
cloak(own, 200)
wait(0.1)
assert(shown(other) > 0.2 and shown(other) < 0.7, `It jumps to {shown(other)}`)
wait(0.2)
assert(shown(other) == 1 and shown(own) == 0.7, `{shown(other)} and {shown(own)}`)
assert(#played == 2 and played[1].name == "CloakOn" and played[1].scale == 0.8 and heard[1] == "CloakOn")
writes = 0
wait(1)
assert(writes == 0, `A mech that stays hidden is written {writes} times a second`)

-- Closer than 200 studs it shimmers between 0.88 and 0.94, which changes at most 10 times a second.
other.PrimaryPart.Position = Vector3.new(0, 50, -150)
wait(0.5)
writes = 0
local low, high = 1, 0
for _ = 1, 4 / FRAME do
	wait(FRAME)
	low, high = math.min(low, shown(other)), math.max(high, shown(other))
end
assert(low >= 0.88 - 1e-9 and low < 0.89 and high <= 0.94 + 1e-9 and high > 0.93, `It wavers from {low} to {high}`)
assert(writes <= 2 * 10 * 4 and writes > 20, `{writes / 2} updates in 4 s`)

-- A part that comes now is as see-through, and one that breaks off shows again and stays so.
local repaired = part()
rawset(repaired, "Parent", other)
table.insert(other.parts, repaired)
other.DescendantAdded.fire(repaired)
assert(repaired.LocalTransparencyModifier >= 0.88)
table.remove(other.parts)
other.DescendantRemoving.fire(repaired)
wait(0.5)
assert(repaired.LocalTransparencyModifier == 0, "A part that broke off stays hidden")

-- A leg is many meshes behind each other. Each of them is fainter than a body block, or the leg gives the cloak away.
local mesh = part(other.parts[1])
rawset(mesh, "Parent", other.parts[1])
other.DescendantAdded.fire(mesh)
for _ = 1, 2 / FRAME do
	wait(FRAME)
	local shows, pieceShows = 1 - shown(other), 1 - mesh.LocalTransparencyModifier
	assert(pieceShows > 0 and pieceShows < shows / 3, `A piece shows {pieceShows}, and a block {shows}`)
end

-- Without a mech in the fight, it counts from the camera.
own:SetAttribute("Armed", nil)
wait(0.5)
assert(mesh.LocalTransparencyModifier == 1, "A piece shows on a mech that is gone")
assert(shown(other) == 1, "A mech in the hangar still counts as the place of its pilot")
camera.CFrame = CFrame.new(0, 50, -300)
wait(0.5)
assert(shown(other) < 0.95, "No shimmer close to the camera")
own:SetAttribute("Armed", true)

-- Going off fades back, and the parts are let go of once it can be seen.
table.clear(played)
uncloak(other)
wait(0.1)
assert(shown(other) > 0.2 and Cloaks.isFading(other), "It jumps back")
wait(0.3)
assert(shown(other) == 0 and not Cloaks.isFading(other))
assert(mesh.LocalTransparencyModifier == 0, "A piece stays see-through after the cloak")
assert(#played == 1 and played[1].name == "CloakOff")
uncloak(own)
wait(0.4)
assert(shown(own) == 0)
writes = 0
wait(1)
assert(writes == 0)

-- The two attributes can arrive one after the other, in either order, with one effect each way.
table.clear(played)
other:SetAttribute("Cloaked", true)
wait(FRAME)
other:SetAttribute("CloakSeen", 200)
wait(0.5)
other:SetAttribute("CloakSeen", nil)
wait(FRAME)
other:SetAttribute("Cloaked", nil)
wait(0.5)
assert(#played == 2 and played[1].name == "CloakOn" and played[2].name == "CloakOff", `{#played} effects`)

-- The old passive hides at once and fully, also from close, and has no effect of its own.
table.clear(played)
cloak(other, nil)
wait(FRAME)
assert(shown(other) == 1, `The passive shows {shown(other)}`)
uncloak(other)
wait(FRAME)
assert(shown(other) == 0 and #played == 0)

-- A mech that arrives cloaked shows nothing of itself and plays nothing.
remove(other)
local late = mechNamed("9", -900)
cloak(late, 200)
add(late)
assert(shown(late) == 1, "A mech that arrives cloaked can be seen")
wait(0.3)
assert(#played == 0)
-- One that leaves while cloaked and comes back without its cloak can be seen.
remove(late)
uncloak(late)
add(late)
wait(0.3)
assert(shown(late) == 0, "It stayed hidden after it came back")
print("ok: a cloak fades, shimmers up close, plays once each way and leaves nothing behind")
