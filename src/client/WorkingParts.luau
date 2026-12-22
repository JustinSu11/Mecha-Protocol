--!strict
-- The parts of a mech that move, shoot or glow: everything but its body blocks. A mech can have 400 blocks and 32 mechs
-- can be in view, so looking through all of them in every frame costs more than the animations themselves.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Parts = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Parts"))

local WorkingParts = {}

type Known = { blocks: { BasePart }, connections: { RBXScriptConnection } }
local known: { [Instance]: Known } = {}

local function forget(mech: Instance)
	local was = known[mech]
	known[mech] = nil
	for _, connection in if was then was.connections else {} do
		connection:Disconnect()
	end
end

-- Don't change the list. It is made again after the mech gains or loses a part.
function WorkingParts.of(mech: Instance): { BasePart }
	local now = known[mech]
	if now then
		return now.blocks
	end
	local blocks: { BasePart } = {}
	for _, block in mech:GetChildren() do
		if block:IsA("BasePart") and Parts.list[block.Name] and not Parts.block[block.Name] then
			table.insert(blocks, block)
		end
	end
	local function changed()
		forget(mech)
	end
	known[mech] = {
		blocks = blocks,
		connections = {
			mech.ChildAdded:Connect(changed),
			mech.ChildRemoved:Connect(changed),
			-- A mech that leaves the world is forgotten as well.
			mech.AncestryChanged:Connect(changed),
		},
	}
	return blocks
end

return WorkingParts
