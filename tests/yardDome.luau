--!nocheck
-- Justin asked on 2026-12-24 how flying mechs are kept from getting out of the hangar's yard. This builds the whole hangar as
-- models/map does, with the real dome of src/server/Dome.luau over the yard, and looks from many places in the yard in every
-- direction: something solid has to stand in the way of each, so no mech gets out and no shot leaves.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local DomeShape = require("../src/server/DomeShape")
local GiantBayKit = require("../.lune/giantBayKit")
local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local yard = GiantBayKit.whole()
local Dome = luau.load(fs.readFile("src/server/Dome.luau"), {
	environment = {
		game = {
			GetService = function()
				return { Shared = {} }
			end,
		},
		require = function()
			return DomeShape
		end,
		script = { Parent = {} },
		typeof = roblox.typeof or typeof,
		Instance = roblox.Instance,
		CFrame = CFrame,
		Vector3 = Vector3,
		Color3 = roblox.Color3,
		Enum = roblox.Enum,
	},
})()
Dome.coverYard(yard)
local dome = yard:FindFirstChild("Dome")
assert(dome, "The yard has no dome")
assert(dome.ModelStreamingMode == roblox.Enum.ModelStreamingMode.Persistent, "The far side of the dome doesn't load")
local middle = GiantBayKit.turn(1).Position

-- Plain numbers, because reading them from a part is slow. Small things and what stands in the yard don't close it.
type Block = { at: { number }, axes: { { number } }, half: { number } }
local blocks: { Block } = {}
local function numbers(vector: Vector3): { number }
	return { vector.X, vector.Y, vector.Z }
end
local highest = 0
for _, part in yard:GetDescendants() do
	if not part:IsA("BasePart") or not part.CanCollide or part.Size.Magnitude < 100 then
		continue
	end
	if part.Parent == dome then
		assert(part.Anchored and part.CanQuery, "Shots and blinks go through the dome")
		highest = math.max(highest, part.CFrame.Position.Y)
	elseif part.Parent.Name == "Yard" then
		continue
	end
	-- A wedge fills half of its box, so it doesn't count as closed.
	if not part:IsA("WedgePart") then
		local frame = part.CFrame
		table.insert(blocks, {
			at = numbers(frame.Position - middle),
			axes = { numbers(frame.RightVector), numbers(frame.UpVector), numbers(frame.LookVector) },
			half = numbers(part.Size / 2),
		})
	end
end
-- Justin was told 1,600 studs, which is as high as the weapons work (docs/maps/giant-bay.md).
assert(math.abs(highest - 1600) < 20, `The dome closes {highest} studs up`)

-- Whether a line from a place goes through a block, in front of it.
local function meets(block: Block, from: { number }, way: { number }): boolean
	local near, far = 0, math.huge
	for index, axis in block.axes do
		local offset, along = 0, 0
		for each = 1, 3 do
			offset += (block.at[each] - from[each]) * axis[each]
			along += way[each] * axis[each]
		end
		if math.abs(along) < 1e-9 then
			if math.abs(offset) > block.half[index] then
				return false
			end
			continue
		end
		local one, other = (offset - block.half[index]) / along, (offset + block.half[index]) / along
		near, far = math.max(near, math.min(one, other)), math.min(far, math.max(one, other))
		if near > far then
			return false
		end
	end
	return true
end

local looks = 0
for _, place in { { 0, 700, 0 }, { 2300, 60, 300 }, { -2900, 500, 900 }, { 700, 1300, -900 } } do
	for turn = 0, 359, 5 do
		-- Up through the dome, and flat and a little down through the gates into the halls behind them.
		for pitch = -4, 88, 4 do
			local flat, up = math.cos(math.rad(pitch)), math.sin(math.rad(pitch))
			local way = { flat * math.sin(math.rad(turn + 0.7)), up, flat * math.cos(math.rad(turn + 0.7)) }
			-- Looking down it ends on the floor.
			local isShut = up < 0 and place[2] / -up < 3000
			for _, block in blocks do
				if isShut then
					break
				end
				isShut = meets(block, place, way)
			end
			assert(isShut, `A mech at {table.concat(place, ", ")} gets out at {turn} degrees, {pitch} up`)
			looks += 1
		end
	end
end
assert(looks > 6000)

-- The server agrees: nowhere in the yard or in a dock counts as outside, and everything over the dome does.
local function holds(x: number, y: number, z: number): boolean
	return Dome.holds(middle + Vector3.new(x, y, z), false)
end
for _, dock in { 0, 90, 180 } do
	local way = CFrame.Angles(0, math.rad(dock), 0)
	for out = 0, 4400, 200 do
		local at = way * Vector3.new(0, 0, out)
		assert(holds(at.X, 100, at.Z), `A mech {out} studs from the middle counts as outside`)
	end
end
assert(not holds(0, 1800, 0) and not holds(3150, 900, 0), "A mech over the dome counts as inside")
-- In a match, the arena decides. No dome is built there in this test.
assert(Dome.holds(middle + Vector3.new(0, 1800, 0), true), "The yard's dome puts mechs in a match back")
print("ok: a mech in the hangar's yard finds no way out in any direction")
