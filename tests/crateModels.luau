--!strict
-- Measure the actual display geometry and sample every lid on its way to the fully open pose, and the little it swings past it.
local rb = require("@lune/roblox")
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local cases = luau.load(fs.readFile("src/client/CrateModels.luau"), {
	environment = {
		Instance = rb.Instance,
		Color3 = rb.Color3,
		Vector3 = rb.Vector3,
		CFrame = rb.CFrame,
		Enum = rb.Enum,
	},
	injectGlobals = true,
})()
local limits = {
	Rustbox = { 12, 8, 8 },
	Lockbox = { 11, 10, 8 },
	Warden = { 12, 10, 9 },
	Doomsday = { 10, 10, 10 },
	Contraband = { 12, 8, 9 },
	Kingpin = { 12, 10, 9 },
}
local V = rb.Vector3.new
local count = 0
for id in require("../src/shared/Crates").list do
	local size = assert(limits[id], id)
	local model, lid = cases.create(id)
	assert(#model.Body:GetChildren() > 0 and #lid:GetChildren() > 0, id)
	local lamps = 0
	for _, o in model:GetDescendants() do
		if not o:IsA("BasePart") then
			continue
		end
		assert(o.Anchored and not o.CanCollide and not o.CanTouch and not o.CanQuery, id)
		if o.Name == "Cracks" then
			lamps += 1
		end
		local half = o.Size / 2
		for _, x in { -1, 1 } do
			for _, y in { -1, 1 } do
				for _, z in { -1, 1 } do
					if o.Shape == rb.Enum.PartType.Wedge and y == 1 and z == -1 then
						continue
					end
					local v = o.CFrame * (half * V(x, y, z))
					assert(
						math.abs(v.X) <= size[1] / 2 + 0.001
							and v.Y <= size[2] + 0.001
							and v.Y >= -0.001
							and math.abs(v.Z) <= size[3] / 2 + 0.001,
						`{id} outside block at {v}`
					)
					if o.Parent == lid then
						for step = 0, 23 do
							local q = cases.motion(id, step / 20) * v
							assert(q.Y >= -0.001, `{id} below deck at {step}`)
							if step == 0 then
								assert((q - v).Magnitude < 0.001, id)
							end
						end
					end
				end
			end
		end
	end
	assert(lamps > 0 and (cases.motion(id, 1) * V(0, 5, 3) - V(0, 5, 3)).Magnitude > 1, id)
	count += 1
end
assert(count == 6)
print("All six crate shells, grade lights and opening paths passed.")
local aura = luau.load(fs.readFile("src/client/CrateAura.luau"), {
	environment = {
		Instance = rb.Instance,
		Color3 = rb.Color3,
		Vector3 = rb.Vector3,
		CFrame = rb.CFrame,
		Enum = rb.Enum,
	},
	injectGlobals = true,
})()

local previous = 0
for tier, id in { "Rustbox", "Lockbox", "Warden", "Doomsday", "Contraband", "Kingpin" } do
	local parent = rb.Instance.new("Folder")
	local update = aura.build(parent, id, false)
	if tier < 3 then
		assert(not update and #parent:GetChildren() == 0)
	else
		assert(update)
		update(rb.CFrame.identity, 0, 0.5, 0)
		local first = parent.CrateAura.Glint.Size
		update(rb.CFrame.identity, 0.37, 1, 0)
		assert(first ~= parent.CrateAura.Glint.Size)
		local parts = parent:GetDescendants()
		assert(#parts > previous and #parts <= 65)
		previous = #parts
		for _, p in parts do
			if p:IsA("BasePart") then
				assert(p.Anchored and not p.CanCollide and not p.CanQuery and not p.CanTouch)
			end
		end
	end
end
