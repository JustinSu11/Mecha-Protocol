--!strict
-- Which parts of a mech move with its body. Walk bounces the body with every step, only on each player's device.
local Parts = require("./Parts")

local BodyParts = {}

-- Everything but legs, wheels and tracks, which stand on the ground. Hover pads, rotors and wings hold the mech up
-- without touching it, so they are part of the body too.
function BodyParts.has(id: string): boolean
	local part = Parts.list[id]
	return part ~= nil and (part.kind ~= "Movement" or part.hover == true or part.lifts == true)
end

-- Whether the block itself moves along. If a part has a model of its own, only the model does, and its block stays where it gets
-- hit.
function BodyParts.bounces(block: Instance): boolean
	return BodyParts.has(block.Name) and not block:FindFirstChild("SkinJoint")
end

return BodyParts
