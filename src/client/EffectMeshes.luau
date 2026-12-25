--!strict
-- The meshes that effects are made of, from the ids in `Shared.FxMeshes`. Each one is loaded once, and copied from then on.
local AssetService = game:GetService("AssetService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FxMeshes = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FxMeshes"))

local EffectMeshes = {}

-- How often a mesh that didn't load is tried again, and the seconds before the first of these tries.
local TRIES, WAITS = 4, 3

local loaded: { [string]: MeshPart } = {}

local function load(name: string, id: string)
	local problem: unknown = nil
	for try = 1, TRIES do
		local isThere, made = pcall(function()
			return AssetService:CreateMeshPartAsync(Content.fromUri(id), {
				-- Thin lines are the first thing that a simpler version of a mesh loses.
				RenderFidelity = Enum.RenderFidelity.Precise,
				CollisionFidelity = Enum.CollisionFidelity.Box,
			})
		end)
		if isThere then
			made.Name = name
			made.CanCollide, made.CanTouch, made.CanQuery = false, false, false
			made.CastShadow = false
			made.Massless = true
			loaded[name] = made
			return
		end
		problem = made
		task.wait(WAITS * try)
	end
	warn(`The mesh {name} of an effect didn't load: {problem}`)
end

function EffectMeshes.start()
	for name, id in FxMeshes do
		task.spawn(load, name, id)
	end
end

-- A new copy of a mesh, at the size it was built. Nothing while it hasn't loaded.
function EffectMeshes.copy(name: string): MeshPart?
	local mesh = loaded[name]
	return if mesh then mesh:Clone() else nil
end

return EffectMeshes
