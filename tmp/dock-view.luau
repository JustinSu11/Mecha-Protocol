-- Read-only. Run in Studio's edit mode (command bar or execute_luau). Lists what stands between the first hangar camera
-- and the pilot's head at one dock, also parts that rays don't see, so two copies of the map can be compared.
local DOCK, HEAD = "Dock32", Vector3.new(-604.2, 4.7, 3540.1)
local dock = workspace:FindFirstChild(DOCK, true)
local out = { `{DOCK}: {dock and #dock:GetDescendants() or "MISSING"} objects` }
local function near(part, point)
	local at = part.CFrame:PointToObjectSpace(point)
	local half = part.Size / 2
	return Vector3.new(math.max(math.abs(at.X) - half.X, 0), math.max(math.abs(at.Y) - half.Y, 0), math.max(math.abs(at.Z) - half.Z, 0)).Magnitude
end
local close = {}
for _, item in workspace:GetDescendants() do
	if item:IsA("BasePart") and not item:IsA("Terrain") and near(item, HEAD) < 20 then
		table.insert(close, item)
	end
end
table.insert(out, `{#close} parts within 20 studs of the head`)
local rig = dock and dock:FindFirstChild("Rig", true)
local facing = rig and (rig.CFrame.LookVector * Vector3.new(1, 0, 1)).Unit or Vector3.zAxis
table.insert(out, `Rig looks {facing}`)
for step = 0, 7 do
	local way = CFrame.Angles(0, step * math.pi / 4, 0):VectorToWorldSpace(-facing)
	local spot = HEAD + way * 14 + Vector3.new(0, 4, 0)
	local seen = {}
	for _, item in close do
		if item.Transparency < 1 then
			local least = math.huge
			for along = 0, 1, 1 / 28 do
				least = math.min(least, near(item, HEAD:Lerp(spot, along)))
			end
			if least < 1 then
				local color = item.Color
				table.insert(seen, `{item:GetFullName()} {item.ClassName} size {item.Size} color {math.round(color.R * 255)},{math.round(color.G * 255)},{math.round(color.B * 255)} T {item.Transparency} query {item.CanQuery} collide {item.CanCollide} camera {math.round(near(item, spot) * 10) / 10}`)
			end
		end
	end
	table.sort(seen)
	table.insert(out, `direction {step}, camera {spot}: {#seen} parts\n    ` .. table.concat(seen, "\n    "))
end
return table.concat(out, "\n")
