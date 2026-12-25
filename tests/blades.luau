-- Blades cut for as long as they touch an enemy, at any speed. The numbers are Robocraft's last ones, of November 15,
-- 2023, as docs/DESIGN.md has them. Runs the real Blades and Contact. Mechs, blocks and the clock are stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local BuildSummary = require("../src/shared/BuildSummary")
local Energy = require("../src/shared/Energy")
local Parts = require("../src/shared/Parts")
local Saw = require("../src/shared/Saw")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3
local function near(a: number, b: number, off: number): boolean
	return math.abs(a - b) <= off
end

-- Cuts a second of a whole mech: 4.5 with one blade, 14.2 with four, 14.9 with six and 29.9 with twelve or more.
for count, rate in { [1] = 4.48, [4] = 14.2, [6] = 14.9, [12] = 29.85, [20] = 29.85 } do
	assert(near(count / Saw.every(count), rate, 1e-6), `{count} blades cut {count / Saw.every(count)} times a second`)
end
for count = 2, 20 do
	assert(count / Saw.every(count) >= (count - 1) / Saw.every(count - 1) - 1e-9, `Blade {count} makes a mech cut less`)
end
assert(Parts.list.JunkBlade.cut == 24, "A Junk blade cuts for 24")

local clock = 100
local beats: { () -> () } = {}
local jammedUntil: number? = nil
type Hit = { mech: any, index: number, damage: number, by: any, means: string, carries: number?, light: boolean? }
local hits: { Hit } = {}
local shredded, sparks = 0, 0
local enemies: { any } = {}
-- The blocks of every mech, for the stand-in of Roblox's own search.
local world: { any } = {}
local immune: any = nil

local modules: { [string]: any } = {
	MechHealth = {
		enemiesOf = function(mech: any)
			local others = {}
			for _, other in enemies do
				if other ~= mech then
					table.insert(others, other)
				end
			end
			return others
		end,
		boxes = function(block: any)
			return { { index = block.index, frame = block.CFrame, size = block.Size } }
		end,
		hitPart = function(
			mech: any,
			index: number,
			damage: number,
			by: any,
			means: string,
			shove: any,
			_: any,
			carries: number?
		)
			if mech == immune then
				return 0, 0
			end
			table.insert(hits, {
				mech = mech,
				index = index,
				damage = damage,
				by = by,
				means = means,
				carries = carries,
				light = shove and shove.light,
			})
			return damage, 0
		end,
		shred = function()
			shredded += 1
		end,
	},
}
local function loadServer(name: string): any
	if string.sub(name, 1, 7) == "shared/" then
		return require(`../src/{name}`)
	end
	if not modules[name] then
		modules[name] = luau.load(fs.readFile(`src/server/{name}.luau`), {
			debugName = name,
			environment = {
				Vector3 = Vector3,
				CFrame = CFrame,
				Enum = { RaycastFilterType = { Exclude = "Exclude" } },
				OverlapParams = {
					new = function()
						return {}
					end,
				},
				workspace = {
					GetServerTimeNow = function()
						return clock
					end,
					GetPartBoundsInBox = function(_, frame: any, size: any, params: any)
						local found = {}
						for _, block in world do
							if not block.Parent or table.find(params.FilterDescendantsInstances, block.Parent) then
								continue
							end
							-- Nothing here is turned, so the boxes line up.
							local off, reach = block.Position - frame.Position, (block.Size + size) / 2
							if
								math.abs(off.X) <= reach.X
								and math.abs(off.Y) <= reach.Y
								and math.abs(off.Z) <= reach.Z
							then
								table.insert(found, block)
							end
						end
						return found
					end,
				},
				game = {
					GetService = function(_, service: string)
						return if service == "RunService"
							then {
								Heartbeat = {
									Connect = function(_, run)
										table.insert(beats, run)
										return {
											Disconnect = function()
												table.remove(beats, table.find(beats, run))
											end,
										}
									end,
								},
							}
							else {
								Shared = setmetatable({}, {
									__index = function(_, other: string)
										return `shared/{other}`
									end,
								}),
							}
					end,
				},
				script = {
					Parent = setmetatable({}, {
						__index = function(_, other: string)
							return other
						end,
					}),
				},
				require = loadServer,
				os = {
					clock = function()
						return clock
					end,
				},
			},
		})()
	end
	return modules[name]
end
local Blades = loadServer("Blades")

type Block = { id: string, at: any }
local function mech(blocks: { Block }): any
	local model: any = { attributes = { Armed = true }, Parent = true, gone = {} }
	function model.IsA()
		return true
	end
	function model:GetAttribute(name: string)
		return if name == "JammedUntil" then jammedUntil else self.attributes[name]
	end
	function model:SetAttribute(name: string, value: any)
		self.attributes[name] = value
	end
	local own = {}
	for index, block in blocks do
		local size = Parts.list[block.id].size
		local part: any = {
			Name = block.id,
			Parent = model,
			index = index,
			Position = block.at,
			CFrame = CFrame.new(block.at),
			Size = Vector3.new(size[1], size[2], size[3]),
		}
		function part.IsA()
			return true
		end
		function part.GetPropertyChangedSignal()
			return {
				Once = function(_, run)
					part.left = run
				end,
			}
		end
		table.insert(own, part)
		table.insert(world, part)
	end
	function model.GetChildren()
		return own
	end
	model.ChildAdded = {
		Connect = function(_, run)
			model.grow = run
			return { Disconnect = function() end }
		end,
	}
	model.Destroying = {
		Once = function(_, run)
			table.insert(model.gone, run)
		end,
	}
	model.blocks = own
	table.insert(enemies, model)
	Blades.add(model, {
		FireAllClients = function()
			sparks += 1
		end,
	})
	return model
end
local function pass(seconds: number)
	for _ = 1, math.round(seconds * 60) do
		clock += 1 / 60
		for _, beat in table.clone(beats) do
			beat()
		end
	end
end
local function clear()
	table.clear(hits)
	table.clear(enemies)
	table.clear(world)
	table.clear(beats)
	shredded, sparks, jammedUntil, immune = 0, 0, nil, nil
end

-- A blade is 44 long and a cube 10, so with its middle at 0 the tip touches a cube at 27.
local TOUCHING, APART = Vector3.new(0, 0, -27), Vector3.new(0, 0, -40)
local ZERO = Vector3.new(0, 0, 0)
local saw = mech({ { id = "JunkBlade", at = ZERO } })
local target = mech({ { id = "JunkCube", at = TOUCHING } })
pass(2)
-- Nobody moves: it cuts at any speed, and for as long as it touches.
assert(near(#hits, 2 * 4.48, 1.1), `One blade cut {#hits} times in 2 seconds`)
for _, hit in hits do
	assert(hit.mech == target and hit.by == saw and hit.index == 1 and hit.damage == 24 and hit.means == "Blade")
	assert(hit.carries == 4 and hit.light, "A cut goes into four more parts and never topples a mech")
end
assert(sparks == #hits and shredded == 0, "Every cut throws sparks")
-- It reaches 3 studs further than its edge, and stops as soon as it is farther away.
for _, case in { { gap = 2.5, cuts = true }, { gap = 3.5, cuts = false } } do
	local spot = TOUCHING - Vector3.new(0, 0, case.gap)
	target.blocks[1].Position, target.blocks[1].CFrame = spot, CFrame.new(spot)
	pass(0.5)
	table.clear(hits)
	pass(1)
	assert(#hits > 0 == case.cuts, `A blade {case.gap} studs away cut {#hits} times`)
end
target.blocks[1].Position, target.blocks[1].CFrame = APART, CFrame.new(APART)
table.clear(hits)
pass(1)
assert(#hits == 0, "A blade cut something it doesn't touch")
-- An EMP switches it off, and so does the end of the fight.
target.blocks[1].Position, target.blocks[1].CFrame = TOUCHING, CFrame.new(TOUCHING)
jammedUntil = clock + 1
pass(0.9)
assert(#hits == 0, "A blade cut during an EMP")
pass(1)
assert(#hits > 0, "The blade stayed off after the EMP")
saw.attributes.Armed = false
table.clear(hits)
pass(1)
assert(#hits == 0, "A blade cut outside a fight")
-- A blade that broke off cuts nothing, and one that a repair brings back does.
saw.attributes.Armed = true
saw.blocks[1].left()
pass(1)
assert(#hits == 0, "A blade that broke off still cut")
saw.grow(saw.blocks[1])
pass(1)
assert(#hits > 0, "A repaired blade didn't cut")
for _, run in saw.gone do
	run()
end
table.clear(hits)
pass(1)
assert(#hits == 0, "The blade of a mech that is gone still cut")

-- Four blades in contact cut 14.2 times a second, at 0.92 energy a cut out of a pool of 100.
clear()
local blocks: { Block } = {}
for i = 1, 4 do
	table.insert(blocks, { id = "JunkBlade", at = Vector3.new(i * 20, 0, 0) })
end
saw = mech(blocks)
local wall: { Block } = {}
for i = 1, 4 do
	table.insert(wall, { id = "JunkCube", at = Vector3.new(i * 20, 0, -27) })
end
mech(wall)
pass(3)
assert(near(#hits, 3 * 14.2, 4), `Four blades cut {#hits} times in 3 seconds`)
-- Every cut costs 0.92 energy, and the pool refills meanwhile, from empty to full in 10 seconds.
local wanted = 100 - 0.92 * #hits + 3 * 10
assert(near(Energy.of(saw, clock), wanted, 2), `{Energy.of(saw, clock)} energy is left instead of {wanted}`)
-- Four blades run dry after about 33 seconds. Then they cut as often as the refill pays for.
pass(33)
table.clear(hits)
pass(10)
assert(near(#hits, 10 * 10 / 0.92, 5), `Empty blades cut {#hits} times in 10 seconds`)

-- A blade that hangs in the air takes nothing from one that touches: eight blades of which one touches cut as often as a
-- single blade, and with two that touch as often as two.
local function rateWith(touching: number, count: number): number
	clear()
	local held: { Block }, cubes: { Block } = {}, {}
	for i = 1, count do
		table.insert(held, { id = "JunkBlade", at = Vector3.new(i * 20, 0, 0) })
		table.insert(cubes, { id = "JunkCube", at = Vector3.new(i * 20, 0, if i <= touching then -27 else -40) })
	end
	mech(held)
	mech(cubes)
	pass(3)
	return #hits / 3
end
assert(near(rateWith(1, 8), 4.48, 0.8), `One of eight blades cuts {#hits / 3} times a second`)
local two = rateWith(2, 2)
assert(two > 4.48 and near(rateWith(2, 8), two, 0.8), `Two of eight blades cut {#hits / 3} times a second`)
assert(near(rateWith(4, 8), 14.2, 1.5), `Four of eight blades cut {#hits / 3} times a second`)

-- What it can't hurt costs it nothing.
clear()
saw = mech({ { id = "JunkBlade", at = ZERO } })
immune = mech({ { id = "JunkCube", at = TOUCHING } })
pass(1)
assert(Energy.of(saw, clock) == Energy.FULL and sparks == 0, "Cutting an ally cost energy")

-- Shred marks what the blade cuts, and a higher grade cuts harder.
clear()
mech({ { id = "SalvageBlade", at = ZERO } })
mech({ { id = "JunkCube", at = TOUCHING } })
pass(0.5)
assert(shredded == #hits and shredded > 0, "Shred didn't mark the part")
assert(near(hits[1].damage, 24 * 1.05 * 0.85, 1e-6), `A Table Saw cuts for {hits[1].damage}`)

-- The garage counts blades as firepower: 24 damage, 4.48 times a second.
local summary = BuildSummary.of({ { id = "JunkFrame" }, { id = "JunkBlade", parent = 1, snap = 1 } }, {})
assert(near(summary.firepower, 24 * 4.48, 1e-6), `A mech with one blade shows {summary.firepower} damage a second`)
print("ok: how often blades cut, contact, EMP, energy, repairs, Shred and firepower")
