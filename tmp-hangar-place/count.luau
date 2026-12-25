-- What the scripts of models/map leave in SoloYard, by name. make.luau counts it on a stand-in of the place, main.luau in the real one.
return function(yard, meshes)
	local ring = yard.HangarRing
	local counts = {}
	local function add(name, by)
		counts[name] = (counts[name] or 0) + by
	end
	for slot = 1, 32 do
		local two = string.format("%02d", slot)
		for _, name in { "Shell", "Look" } do
			local model = ring:FindFirstChild(name .. two)
			add(`{name}s`, if model then 1 else 0)
			add(`parts of the {name}s`, if model then #model:GetChildren() else 0)
		end
		for _, part in ring.Docks[`Dock{two}`]:GetDescendants() do
			local piece = string.match(part.Name, "^(%a+) %a+%d*$")
			if part:IsA("MeshPart") and piece and meshes[piece] then
				add("meshes of the docks", 1)
			end
		end
	end
	for _, name in { "Yard", "YardLook", "YardTargets", "OuterGround" } do
		local model = ring:FindFirstChild(name)
		add(name, if model then #model:GetChildren() else 0)
	end
	for _, name in { "Overhead", "BehindMech", "ServiceArm", "StageScreen", "StageStrip" } do
		add(`tag {name}`, 0)
	end
	for _, item in ring:GetDescendants() do
		for _, name in { "Overhead", "BehindMech", "ServiceArm", "StageScreen", "StageStrip" } do
			if item:HasTag(name) then
				add(`tag {name}`, 1)
			end
		end
	end
	return counts
end
