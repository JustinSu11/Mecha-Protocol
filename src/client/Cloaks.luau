--!strict
-- Hides cloaked mechs on this player's device. Players can still faintly see their own. A cloaking part fades in and out,
-- and from up close it leaves a faint shimmer that others can see. Mechs that leave fade out.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local EachChild = require(script.Parent:WaitForChild("EachChild"))

local Cloaks = {}

local OWN = 0.7
-- How long a mech that leaves takes to fade, in seconds.
local LEAVE_TIME = 0.25
-- How long a cloaking part takes to fade a mech from shown to fully hidden, in seconds.
local FADE_TIME = 0.25
-- The shimmer: how see-through it is, how far it wavers to both sides, and how long one waver takes.
local SHIMMER, WAVER, WAVE_TIME = 0.91, 0.03, 2
-- How often a shimmer wavers, and how often the distance to it is looked at, in seconds.
local STEP = 0.1
-- A model is many meshes behind each other, so a leg shows much more than a body block that is as see-through. The fainter a
-- mech gets, the closer the pieces of a model come to this share of what shows of a block.
local PIECE = 0.15

-- A mech that is cloaked or still fading back. `items` is everything in it that can be see-through, and `shown` is how
-- see-through it is now. `seen` is from how many studs others see a shimmer, set only by a cloaking part and kept until
-- the mech can be seen again.
type Cloak = {
	items: { [Instance]: true },
	shown: number,
	target: number,
	seen: number?,
	connections: { RBXScriptConnection },
}

local cloaks: { [Instance]: Cloak } = {}

local function setHidden(item: Instance, hidden: number)
	if item:IsA("BasePart") or item:IsA("Decal") then
		item.LocalTransparencyModifier = hidden
	end
end

-- Hides something of a cloaked mech: a block, which is right in the mech, or a piece of a block's model.
local function cloakItem(mech: Instance, item: Instance, hidden: number)
	local shows = 1 - hidden
	setHidden(item, if item.Parent == mech then hidden else 1 - shows * (PIECE + (1 - PIECE) * shows))
end

-- Sets how see-through a thing and everything in it is, from 0 for not at all to 1.
function Cloaks.fade(root: Instance, hidden: number)
	setHidden(root, hidden)
	for _, item in root:GetDescendants() do
		setHidden(item, hidden)
	end
end

-- Whether a cloak still decides how see-through the parts of this mech are.
function Cloaks.isFading(mech: Instance): boolean
	return cloaks[mech] ~= nil
end

local function show(mech: Instance, cloak: Cloak, hidden: number)
	if hidden == cloak.shown then
		return
	end
	cloak.shown = hidden
	for item in cloak.items do
		cloakItem(mech, item, hidden)
	end
end

local function forget(mech: Instance)
	local cloak = cloaks[mech]
	if cloak then
		cloaks[mech] = nil
		for _, connection in cloak.connections do
			connection:Disconnect()
		end
	end
end

local function begin(mech: Instance): Cloak
	local cloak: Cloak = { items = {}, shown = 0, target = 0, seen = nil, connections = {} }
	cloaks[mech] = cloak
	for _, item in mech:GetDescendants() do
		if item:IsA("BasePart") or item:IsA("Decal") then
			cloak.items[item] = true
		end
	end
	-- A part that breaks off can be seen again, and so can one that streams out and comes back after the cloak.
	local removing = mech.DescendantRemoving:Connect(function(item)
		cloak.items[item] = nil
		setHidden(item, 0)
	end)
	table.insert(cloak.connections, removing)
	return cloak
end

-- A mech can arrive already cloaked, and its parts can arrive later than the mech. Without a cloak, what a part gets later,
-- such as a finer mesh, is as see-through as the part is by then, because more than a cloak hides parts.
local function arrive(mech: Instance, item: Instance)
	local cloak = cloaks[mech]
	if not cloak then
		local part = item:FindFirstAncestorWhichIsA("BasePart")
		setHidden(item, if part then part.LocalTransparencyModifier else 0)
	elseif item:IsA("BasePart") or item:IsA("Decal") then
		cloak.items[item] = true
		cloakItem(mech, item, cloak.shown)
	end
end

-- Where this player looks on from: their own mech while it is in a fight, or else the camera.
local function eye(mechs: Instance, own: string): Vector3?
	local mech = mechs:FindFirstChild(own)
	local root = if mech and mech:IsA("Model") and mech:GetAttribute("Armed") == true then mech.PrimaryPart else nil
	if root then
		return root.Position
	end
	local camera = workspace.CurrentCamera
	return if camera then camera.CFrame.Position else nil
end

-- How see-through a mech should be now.
local function targetOf(mechs: Instance, mech: Instance, cloak: Cloak, own: string): number
	if mech:GetAttribute("Cloaked") ~= true then
		return 0
	end
	local seen = mech:GetAttribute("CloakSeen")
	if typeof(seen) == "number" then
		cloak.seen = seen
	end
	if mech.Name == own then
		return OWN
	end
	local from = eye(mechs, own)
	local root = if mech:IsA("Model") then mech.PrimaryPart else nil
	local near = cloak.seen
	if near and from and root and (root.Position - from).Magnitude < near then
		return SHIMMER + WAVER * math.sin(os.clock() * 2 * math.pi / WAVE_TIME)
	end
	return 1
end

function Cloaks.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local own = tostring(Players.LocalPlayer.UserId)
	EachChild.watch(mechs, function(mech)
		local function changed()
			if mech:GetAttribute("Cloaked") == true and not cloaks[mech] then
				begin(mech)
			end
		end
		local connection = mech:GetAttributeChangedSignal("Cloaked"):Connect(changed)
		local added = mech.DescendantAdded:Connect(function(item)
			arrive(mech, item)
		end)
		-- One that arrives cloaked doesn't fade: it was never shown here.
		changed()
		local cloak = cloaks[mech]
		if cloak then
			cloak.target = targetOf(mechs, mech, cloak, own)
			show(mech, cloak, cloak.target)
		end
		return function()
			connection:Disconnect()
			added:Disconnect()
			-- A mech that streams out keeps what was set here, and may come back without its cloak.
			local left = cloaks[mech]
			if left then
				show(mech, left, 0)
				forget(mech)
			end
		end
	end)

	local looked = 0
	RunService.PreRender:Connect(function(passed)
		if not next(cloaks) then
			return
		end
		looked += passed
		local isDue = looked >= STEP
		if isDue then
			looked = 0
		end
		for mech, cloak in table.clone(cloaks) do
			local isCloaked = mech:GetAttribute("Cloaked") == true
			-- The passive jumps, as it always has. A cloaking part fades.
			local isSoft = cloak.seen ~= nil or mech:GetAttribute("CloakSeen") ~= nil
			local isFading = cloak.shown ~= cloak.target
			local turned = isCloaked ~= (cloak.target > 0)
			if isDue or isFading or turned then
				cloak.target = targetOf(mechs, mech, cloak, own)
			end
			local gap = cloak.target - cloak.shown
			local step = if isSoft then passed / FADE_TIME else 1
			-- A shimmer that wavers moves so little that it is only written now and then.
			local isWaver = math.abs(gap) <= 2 * WAVER and cloak.target > OWN and cloak.target < 1
			if isDue or not isWaver then
				show(mech, cloak, if math.abs(gap) <= step then cloak.target else cloak.shown + math.sign(gap) * step)
			end
			if not isCloaked and cloak.shown == 0 then
				forget(mech)
			end
		end
	end)

	local leaving = assert(workspace:WaitForChild("Leaving", math.huge))
	leaving.ChildAdded:Connect(function(shell)
		local gone = 0
		while gone < 1 and shell.Parent do
			gone = math.min(gone + RunService.PreRender:Wait() / LEAVE_TIME, 1)
			Cloaks.fade(shell, gone)
		end
	end)
end

return Cloaks
