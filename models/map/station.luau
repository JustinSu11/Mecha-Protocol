--!nocheck
-- Gives the pilot rig and the builder's desk of a dock the size of a pilot, who is about 5 studs tall. Both were drawn
-- about twice as big. Justin saw it on 2026-12-24.
--
-- Run it in Studio once for each dock, after dock.luau: `require(station)(dockModel)`. It knows the rig and desk of dock.py
-- and the older ones. A dock that has its size already stays as it is. dock.luau makes them big again, so clear the
-- attribute PilotSized of the dock before you run that one again.

-- How much of the drawn size stays, and how far the desk stands from the rig then, next to how far it stood. The older
-- desk had its keyboard at the right height, so only its tall board comes down.
local DRAWN = { rig = 0.6, desk = 0.65, apart = 0.74 }
local OLDER = { rig = 0.72, desk = 0.85, apart = 0.8 }
-- The hall's floor lies this far under the middle of MechSpot.
local FLOOR = -0.2
-- From a pilot's soles to the middle of their body.
local BODY = 3
-- Where the harness cables end while nobody is plugged in, from the middle of a pilot's body: beside each shoulder. Plugging
-- in swings them up and in by about 0.3 (src/client/DockMotion.luau), so then they end just over the shoulders.
local SHOULDER = Vector3.new(1.4, 0.75, 0)
-- How far from the pilot the power cable on the floor ends. clutter.luau laid it to the middle of the rig. What is left of
-- a length and shorter than SCRAP goes too.
local CLEAR, SCRAP = 5, 1
-- How high dock.py drew the round base of the rig, and how wide.
local BASE, WIDE = 1.05, 10.4

return function(dock)
	if dock:GetAttribute("PilotSized") then
		return
	end
	local spot = dock.MechSpot.CFrame
	local rig, controls = dock.PilotRig, dock.BuilderControls
	local drawn = rig:FindFirstChild("DockRig Primary") ~= nil
	local size = if drawn then DRAWN else OLDER

	-- Where a marker stands on the floor, turned like the dock.
	local function under(marker)
		local at = spot:PointToObjectSpace(marker.CFrame.Position)
		return Vector3.new(at.X, FLOOR, at.Z)
	end
	local function shrink(part, from, to, by)
		local place = spot:ToObjectSpace(part.CFrame)
		part.Size *= by
		part.CFrame = spot * (CFrame.new(to + (place.Position - from) * by) * place.Rotation)
	end

	local rigAt = under(dock.Rig)
	local desk = controls:FindFirstChild("DockDesk Primary") or controls:FindFirstChild("Pedestal")
	-- The middle of dock.py's desk is a little behind the middle of that mesh, which doesn't matter for moving it.
	local deskAt = under(desk)
	local deskTo = rigAt + (deskAt - rigAt) * size.apart

	for _, part in rig:GetDescendants() do
		if part:IsA("BasePart") and part.Name ~= "PlugIn" then
			shrink(part, rigAt, rigAt, size.rig)
		end
	end
	for _, part in controls:GetDescendants() do
		if part:IsA("BasePart") then
			local box = part.Size
			shrink(part, deskAt, deskTo, size.desk)
			if part.Name == "BuildHere" then
				-- Its prompt stays at the height of a pilot.
				part.Size = box
				local at = under(part)
				part.CFrame = spot * CFrame.new(at.X, FLOOR + BODY, at.Z) * spot:ToObjectSpace(part.CFrame).Rotation
			end
		end
	end

	-- What dock.luau made around them: the solid parts and the sign on the board.
	if drawn then
		for _, part in dock:GetDescendants() do
			if part:GetAttribute("DockPiece") and part:IsA("BasePart") then
				if part.Name == "Arm" then
					shrink(part, rigAt, rigAt, size.rig)
				elseif part.Name == "Desk" or part.Name == "Build sign" then
					shrink(part, deskAt, deskTo, size.desk)
				end
			end
		end
	end

	-- The base had nothing solid in it, so pilots sank in: up to their shins at dock.py's rig, and with their soles at the
	-- older ones. Those have a round plate that lies on its side, so its X points up.
	local top, wide = BASE * size.rig + FLOOR * (1 - size.rig), WIDE * size.rig
	if not drawn then
		local plate = rig.Footplate
		top, wide = spot:PointToObjectSpace(plate.CFrame.Position).Y + plate.Size.X / 2, plate.Size.Y
	end
	local base = Instance.new("Part")
	base.Name = "Rig base"
	base.Shape = Enum.PartType.Cylinder
	base.Size = Vector3.new(top - FLOOR, wide, wide)
	base.CFrame = spot * CFrame.new(rigAt.X, (top + FLOOR) / 2, rigAt.Z) * CFrame.Angles(0, 0, math.rad(90))
	base.Transparency = 1
	base.Anchored = true
	base.CastShadow, base.CanTouch = false, false
	base:SetAttribute("DockPiece", true)
	base.Parent = if drawn then dock.Solids else rig
	local marker = spot:ToObjectSpace(dock.Rig.CFrame)
	dock.Rig.CFrame = spot * (CFrame.new(rigAt.X, top + BODY, rigAt.Z) * marker.Rotation)
	local pilot = spot:PointToObjectSpace(dock.Rig.CFrame.Position)
	for _, part in rig:GetDescendants() do
		if part.Name == "Umbilical" then
			local place = spot:ToObjectSpace(part.CFrame)
			local along = place.RightVector * part.Size.X / 2
			local top = place.Position + (if along.Y > 0 then along else -along)
			-- Each cable stays on the side of the arm that it hangs from, seen from the pilot.
			local out = Vector3.new(top.X - pilot.X, 0, top.Z - pilot.Z).Unit
			local to = pilot + out * SHOULDER.X + Vector3.new(0, SHOULDER.Y, 0)
			part.Size = Vector3.new((to - top).Magnitude, part.Size.Y, part.Size.Z)
			part.CFrame = spot * CFrame.lookAt((top + to) / 2, to) * CFrame.Angles(0, math.pi / 2, 0)
		end
	end
	local clutter = dock:FindFirstChild("Clutter")
	for _, part in if clutter then clutter:GetChildren() else {} do
		if part:IsA("BasePart") and part.Material == Enum.Material.Rubber then
			local place = spot:ToObjectSpace(part.CFrame)
			local along, long = place.RightVector, part.Size.X
			local from = (place.Position - along * long / 2 - pilot) * Vector3.new(1, 0, 1)
			-- Where the length enters and leaves the circle around the pilot, in studs from its first end.
			local nearest = -from:Dot(along)
			local beside = (from + along * nearest).Magnitude
			if beside < CLEAR then
				local half = math.sqrt(CLEAR ^ 2 - beside ^ 2)
				local first, last = nearest - half, nearest + half
				if first < long and last > 0 then
					-- One end lies in the circle, or both do. The longer rest stays.
					local a, b = 0, first
					if long - last > first then
						a, b = last, long
					end
					if b - a < SCRAP then
						part:Destroy()
					else
						part.Size = Vector3.new(b - a, part.Size.Y, part.Size.Z)
						part.CFrame = spot * (place * CFrame.new((a + b - long) / 2, 0, 0))
					end
				end
			end
		end
	end
	local plug = rig:FindFirstChild("PlugIn")
	if plug then
		plug.CFrame = dock.Rig.CFrame
	end
	dock:SetAttribute("PilotSized", true)
end
