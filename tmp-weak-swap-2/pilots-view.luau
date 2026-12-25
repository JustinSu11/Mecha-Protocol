-- Run in EDIT mode of the LOCAL copy, before and after pilots.luau. Stands the eight pilots in three rows far from the map: straight, with the
-- head 12 degrees down, and 12 degrees up. Delete workspace.PilotView afterwards. Camera: see JOB.md.
local ServerStorage = game:GetService("ServerStorage")
local old = workspace:FindFirstChild("PilotView")
if old then
	old:Destroy()
end
local view = Instance.new("Folder")
view.Name, view.Parent = "PilotView", workspace
local looks = ServerStorage.PilotLooks:GetChildren()
table.sort(looks, function(a, b)
	return a.Name < b.Name
end)
for row, nod in { 0, -12, 12 } do
	for n, look in looks do
		local pilot = look:Clone()
		pilot.Name = `{look.Name}{nod}`
		pilot.HumanoidRootPart.Anchored = true
		pilot:PivotTo(CFrame.new(-4000 + (n - 1) * 7, 12900 - row * 10, 0))
		pilot.Parent = view
		-- The neck is an AnimationConstraint, which only moves in Play, so the head and what it wears are turned by hand.
		local neck = pilot.UpperTorso.NeckRigAttachment.WorldCFrame
		pilot.Head.CFrame = neck * CFrame.Angles(math.rad(nod), 0, 0) * neck:Inverse() * pilot.Head.CFrame
	end
end
for n, look in looks do
	local worn = look:FindFirstChild("Workwear")
	print(`PILOT {n} {look.Name}: {if worn then #worn:GetChildren() else 0} worn pieces, {#look:GetDescendants()} descendants`)
end
