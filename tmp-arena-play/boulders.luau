-- Edit, command bar, only in the test copy: makes the 66 loose boulders on open ground half as large, as models/map/arena_places.py makes them
-- from now on (the biggest mechs got stuck on one, 53 studs high). The next Play then drives only the giants' tours 9, 10, 11 and 13.
local SPOTS = {
	2625,
	6690,
	2796,
	-6629,
	-3059,
	-6462,
	1944,
	6913,
	3810,
	-6092,
	-5762,
	4390,
	5412,
	-5066,
	-4482,
	-5479,
	4201,
	-5734,
	-7370,
	-245,
	-6272,
	3196,
	-4337,
	-5949,
	1857,
	1704,
	-1698,
	-6871,
	620,
	-4811,
	2947,
	6932,
	-2821,
	6558,
	-7386,
	1121,
	-5,
	7541,
	334,
	2008,
	-2981,
	5503,
	4816,
	5757,
	3921,
	-6337,
	-1339,
	-1960,
	-3422,
	4167,
	-7019,
	-1311,
	3570,
	-6276,
	-4541,
	5975,
	6353,
	-326,
	-783,
	3569,
	-2226,
	-1294,
	7487,
	741,
	2141,
	7271,
	4433,
	-5621,
	-6238,
	-1129,
	2376,
	-7210,
	-3665,
	-6592,
	-464,
	-7267,
	-180,
	7556,
	6905,
	-1586,
	7129,
	2737,
	-5670,
	-4279,
	4921,
	5473,
	5960,
	3872,
	-4791,
	5636,
	6512,
	3005,
	777,
	-6394,
	-4946,
	-4960,
	7066,
	1145,
	-4247,
	-6222,
	-2161,
	-6820,
	6237,
	-4049,
	-6122,
	-4340,
	-1026,
	6999,
	5425,
	4642,
	-3936,
	-3484,
	-7290,
	-1765,
	-6125,
	3985,
	-4608,
	-5776,
	2640,
	-7031,
	-3300,
	-6832,
	-3200,
	3838,
	-999,
	-7006,
	-4613,
	-6165,
	-2276,
	1463,
	645,
	7540,
}
local arena = workspace.SoloYard.Arena
local middle = arena:GetAttribute("Middle")
local onlyGround = RaycastParams.new()
onlyGround.FilterType = Enum.RaycastFilterType.Include
onlyGround.FilterDescendantsInstances = { workspace.Terrain }
local boulders = {}
for _, model in arena:GetDescendants() do
	if model:IsA("Model") and model.Name:find("^Boulder%d$") then
		table.insert(boulders, model)
	end
end
local done = 0
for index = 1, #SPOTS, 2 do
	local spot = Vector3.new(middle.X + SPOTS[index], 0, middle.Z + SPOTS[index + 1])
	for _, model in boulders do
		local at = model:GetPivot()
		if not model:GetAttribute("Halved") and (Vector3.new(at.X, 0, at.Z) - spot).Magnitude < 3 then
			local hit = workspace:Raycast(at.Position + Vector3.yAxis * 200, Vector3.yAxis * -600, onlyGround)
			local ground = if hit then hit.Position.Y else at.Y
			for _, part in model:GetDescendants() do
				if part:IsA("BasePart") then
					local offset = at:ToObjectSpace(part.CFrame)
					part.Size *= 0.5
					part.CFrame = at * (CFrame.new(offset.Position * 0.5) * offset.Rotation)
				end
			end
			model:PivotTo(at + Vector3.yAxis * ((at.Y - ground) * -0.5))
			model:SetAttribute("Halved", true)
			done += 1
		end
	end
end
print("ARENABOULDERS", done, "of 66 are half as large now")
local test
for _, item in game:GetService("ServerScriptService"):GetDescendants() do
	if
		item:IsA("Script")
		and item.Source:find("ARENATEST", 1, true)
		and item.Source:find("local function legs", 1, true)
	then
		test = item
	end
end
if test then
	local source = test.Source
	source = source:gsub(
		"if path%.build == name then",
		"if path.build == name and (tour >= 9 and tour <= 11 or tour == 13) then",
		1
	)
	source = source:gsub('try%(drive, "small"%)', "", 1)
	test.Source = source
end
print("ARENABOULDERS the next Play drives only four tours:", test ~= nil)
