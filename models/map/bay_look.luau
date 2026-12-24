--!nocheck
-- Puts the modeled pieces of docs/maps/hangar-look.md in front of the plain parts that giant_bay.luau built.
--
-- `local dress = require(bay_look)(require(bay_pieces), ids)` loads the meshes and pictures by their uploads in models/assets.json.
-- `dress(yard, slot)` then dresses one bay and its dock. Build them first. Nothing this places is solid.
-- Running it again replaces only what it made.
local Plan = require(script.Parent.giant_plan)
local LookKit = require(script.Parent.look_kit)
-- From the middle of the ring to the middle of a dock, where the layout counts from.
local DOCK = Plan.DOCK
-- What the modeled pieces take the place of. The other plain parts stay as the dark ground behind them.
local HIDDEN = { RoofBeam = true, HallLamp = true, PierFoot = true, WallFoot = true }
local GROUND = { Wall = "#3A3E43", Lintel = "#3A3E43", Pier = "#6E7071", Roof = "#33373A" }
-- The plates in the dock's floor take the floor's picture. FLOOR in dock_skin.py has the same two.
local DOCK_FLOOR = { ["DockFloor Primary"] = "#5B5F63", ["DockFloor Secondary"] = "#7B8084" }

return function(list, ids)
	local looks = LookKit.looks(ids)
	local source = LookKit.sources(list, ids, looks)

	return function(yard, slot)
		local ring = yard.HangarRing
		local two = string.format("%02d", slot)
		local shell = ring[`Shell{two}`]
		local bay = Plan.axes(yard, slot)

		local old = ring:FindFirstChild(`Look{two}`)
		if old then
			old:Destroy()
		end
		local look = Instance.new("Model")
		look.Name = `Look{two}`
		look:SetAttribute("Slot", slot)
		local layout = list.layouts[if slot % 2 == 1 then "Odd" else "Even"]
		for _, item in layout do
			local part = LookKit.place(source, list, item, bay * CFrame.new(0, 0, DOCK), slot)
			-- The light in the hangar comes from one side through the roof. Only what stands in the hall throws a shadow.
			part.CastShadow = string.match(part.Name, "^Prop") ~= nil
			-- The arms that src/client/ServiceArms.luau drives up to the mech: 1 on the right, -1 on the left. It also needs
			-- the middle of the floor under the mech.
			if item.service then
				part:SetAttribute("Side", item.service)
				part:SetAttribute("Dock", bay * CFrame.new(0, 0, DOCK))
				part:AddTag("ServiceArm")
			end
			-- What hangs over the mechs, so the game can hide it for a pilot whose mech is too tall for the room.
			if string.match(part.Name, "^BayRoof") then
				part:AddTag("Overhead")
			end
			part.Parent = look
		end
		for _, part in shell:GetChildren() do
			if part:IsA("BasePart") then
				part.CastShadow = false
				if HIDDEN[part.Name] then
					part.Transparency = 1
				elseif GROUND[part.Name] then
					part.Color = Color3.fromHex(GROUND[part.Name])
				end
			end
		end
		look.Parent = ring

		local dressed = 0
		local dock = ring.Docks:FindFirstChild(`Dock{two}`)
		for _, part in if dock then dock:GetDescendants() else {} do
			local piece = string.match(part.Name, "^(%a+) ")
			local lift = piece == "DockGate" or piece ~= nil and string.match(piece, "^Lift") ~= nil
			if
				part:IsA("MeshPart")
				and piece
				and (lift or string.match(piece, "^Dock"))
				and not string.match(part.Name, "Glow")
			then
				local tint = DOCK_FLOOR[part.Name]
				local skin = (if tint then looks.floor elseif lift then looks.machine else looks.trim):Clone()
				if tint then
					skin.Color = Color3.fromHex(tint)
				end
				part.Color = Color3.new(1, 1, 1)
				part.Material = Enum.Material.SmoothPlastic
				for _, old in part:GetChildren() do
					if old:IsA("SurfaceAppearance") then
						old:Destroy()
					end
				end
				skin.Parent = part
				dressed += 1
			end
		end
		return `Bay {two}: {#layout} pieces, {dressed} meshes of the dock`
	end
end
