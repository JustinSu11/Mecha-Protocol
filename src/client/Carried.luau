--!strict
-- The guns a mech carries, for the screens that ask in every frame. A mech can have 400 parts, so they are read once, and
-- again only when it gains or loses one. The server reads them fresh, as a part can break off in the middle of its work.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local WeaponPick = require(Shared:WaitForChild("WeaponPick"))

local Carried = {}

-- `guns` are the parts that are guns and still on, in build order. `all` and `carried` are as in WeaponPick.
export type Guns = { guns: { string }, all: { string }, carried: { string } }

type Known = { read: Guns, connections: { RBXScriptConnection } }
local known: { [Instance]: Known } = {}

local function forget(mech: Instance)
	local was = known[mech]
	known[mech] = nil
	for _, connection in if was then was.connections else {} do
		connection:Disconnect()
	end
end

-- Don't change the lists. They are made again after the mech gains or loses a part.
function Carried.of(mech: Instance): Guns
	local now = known[mech]
	if now then
		return now.read
	end
	local guns: { string } = {}
	for _, id in WeaponPick.ids(mech) do
		if WeaponPick.kindOf(id) then
			table.insert(guns, id)
		end
	end
	local read = { guns = guns, all = WeaponPick.all(mech, guns), carried = WeaponPick.carried(mech, guns) }
	local function changed()
		forget(mech)
	end
	known[mech] = {
		read = read,
		connections = {
			mech.ChildAdded:Connect(changed),
			mech.ChildRemoved:Connect(changed),
			-- A mech that leaves the world is forgotten as well.
			mech.AncestryChanged:Connect(changed),
			mech:GetAttributeChangedSignal("Kinds"):Connect(changed),
		},
	}
	return read
end

return Carried
