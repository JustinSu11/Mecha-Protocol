--!strict
-- Keeps the lights over the places of the arena thin, whether a player looks at them from next to the mast or from across the
-- map. models/map/wrecks.luau makes them and gives each layer a width. The rules are in `Shared.SiteBeams`.
local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Rules = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("SiteBeams"))

local SiteBeams = {}

local TAG = "SiteBeam"
-- Seconds between two looks. A mech needs longer to change its distance by a pixel's worth.
local EVERY = 0.1
-- A width that is off by less than this share stays as it is.
local SAME = 0.06

type Layer = { beam: Beam, share: number, clear: NumberSequence }
type Light = { foot: BasePart, layers: { Layer }, width: number, strength: number }

local function read(foot: BasePart): Light
	local layers: { Layer } = {}
	local core = math.huge
	for _, beam in foot:GetChildren() do
		if beam:IsA("Beam") then
			core = math.min(core, beam.Width0)
			table.insert(layers, { beam = beam, share = beam.Width0, clear = beam.Transparency })
		end
	end
	for _, layer in layers do
		layer.share /= core
	end
	return { foot = foot, layers = layers, width = 0, strength = -1 }
end

local function show(light: Light, eye: Vector3)
	local off = light.foot.Position - eye
	local distance = Vector3.new(off.X, 0, off.Z).Magnitude
	local width, strength = Rules.width(distance), Rules.strength(distance)
	if math.abs(width - light.width) > light.width * SAME then
		light.width = width
		for _, layer in light.layers do
			layer.beam.Width0, layer.beam.Width1 = width * layer.share, width * layer.share
		end
	end
	if strength ~= light.strength then
		light.strength = strength
		for _, layer in light.layers do
			layer.beam.Enabled = strength > 0
			local points = {}
			for _, point in layer.clear.Keypoints do
				table.insert(points, NumberSequenceKeypoint.new(point.Time, 1 - (1 - point.Value) * strength))
			end
			layer.beam.Transparency = NumberSequence.new(points)
		end
	end
end

function SiteBeams.start()
	local lights: { [Instance]: Light } = {}
	local function add(foot: Instance)
		if foot:IsA("BasePart") and foot:IsDescendantOf(workspace) then
			lights[foot] = read(foot)
		end
	end
	CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
	CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(foot)
		lights[foot] = nil
	end)
	for _, foot in CollectionService:GetTagged(TAG) do
		add(foot)
	end
	while true do
		local camera = workspace.CurrentCamera
		if camera then
			for _, light in lights do
				show(light, camera.CFrame.Position)
			end
		end
		task.wait(EVERY)
	end
end

return SiteBeams
