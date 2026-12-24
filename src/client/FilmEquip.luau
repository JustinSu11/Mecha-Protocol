--!strict
-- Puts the part from a crate on a film copy of a mech, where it can aim and kick back like a real one. `Shared.FilmSwap`
-- picks what makes way for it.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local FilmSwap = require(Shared:WaitForChild("FilmSwap"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local PartBlock = require(Shared:WaitForChild("PartBlock"))
local Parts = require(Shared:WaitForChild("Parts"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local FilmMechs = require(script.Parent:WaitForChild("FilmMechs"))

local FilmEquip = {}

-- A new part may reach this far into a block beside it, in studs.
local SINK = 2

export type Held = {
	-- The new part on the copy.
	block: BasePart,
	-- Where it sits, seen from the copy's root.
	mount: CFrame,
	-- The end of the barrel in the world. Its LookVector points where it shoots.
	muzzle: () -> CFrame,
	size: Vector3,
	-- Moves its live effects. Call it on every frame with the time in seconds.
	play: (now: number) -> (),
	-- Turns its model toward a point in the world, or straight ahead, `back` studs kicked back. `top` is the side that stays up.
	aim: (at: Vector3?, back: number, top: Vector3?) -> (),
	-- Which side of it is up when the copy's root stands at `stand` and it points at `target`.
	topOf: (stand: CFrame, target: Vector3) -> Vector3,
	-- Holds it off its mount: the position is in studs along the copy's own right, up and back, and the turn is around the
	-- part's middle. `CFrame.identity` is mounted.
	slide: (away: CFrame) -> (),
	-- Takes every other weapon and gadget out of the picture, or brings them back. The body and what the mech moves on always stay.
	-- Call it in every frame of a shot, because the guns get new pieces and effects when the camera comes close.
	alone: (isAlone: boolean) -> (),
	destroy: () -> (),
}

-- Which way each side of a part points, seen from the part.
local SIDES: { [Parts.Face]: Vector3 } = {
	Top = Vector3.yAxis,
	Bottom = -Vector3.yAxis,
	Left = -Vector3.xAxis,
	Right = Vector3.xAxis,
	Front = -Vector3.zAxis,
	Back = Vector3.zAxis,
}

-- How far a box of `size` turned like `frame` reaches from its middle along `way`, which is 1 long.
local function half(frame: CFrame, size: Vector3, way: Vector3): number
	return (
		math.abs(frame.RightVector:Dot(way)) * size.X
		+ math.abs(frame.UpVector:Dot(way)) * size.Y
		+ math.abs(frame.LookVector:Dot(way)) * size.Z
	) / 2
end

-- How far what shows of a part reaches past `from` along `way`, in studs.
local function past(block: BasePart, from: Vector3, way: Vector3): number
	local all = block:GetDescendants()
	table.insert(all, block)
	local most = -math.huge
	for _, item in all do
		if item:IsA("BasePart") and item.Transparency < 1 then
			most = math.max(most, (item.Position - from):Dot(way) + half(item.CFrame, item.Size, way))
		end
	end
	return if most == -math.huge then half(block.CFrame, block.Size, way) else most
end

-- The turn of a part that sits on the side of a block that points `out`, facing as far forward as it can.
local function forward(id: string, out: Vector3): CFrame
	local face = MechLayout.faceAlong({ x = out.X, y = out.Y, z = out.Z })
	local best, ahead = CFrame.identity, -math.huge
	for turn = 0, 3 do
		local spot = MechLayout.gridSpot(id, { x = 0, y = 0, z = 0 }, face, turn)
		local facing = PartBlock.frame(spot).Rotation
		if facing.LookVector:Dot(-Vector3.zAxis) > ahead + 0.01 then
			best, ahead = facing, facing.LookVector:Dot(-Vector3.zAxis)
		end
	end
	return best
end

-- How far a part that shows reaches from the root's middle along one of the root's directions.
local function edge(block: BasePart, root: BasePart, way: Vector3): number
	return past(block, root.Position, root.CFrame:VectorToWorldSpace(way))
end

-- A wider part can reach deep into the blocks beside it, toward the mech's middle. This is how far it moves out to the side
-- so that it reaches no further into them than the old part did, which reached to `was` from the middle.
local function aside(block: BasePart, root: BasePart, boxes: { FilmSwap.Box }, skip: number?, was: number?): number
	local x = root.CFrame:PointToObjectSpace(block.Position).X
	local side = math.sign(x)
	local inner = -edge(block, root, -Vector3.xAxis * side)
	local low, high = -edge(block, root, -Vector3.yAxis), edge(block, root, Vector3.yAxis)
	local front, back = -edge(block, root, -Vector3.zAxis), edge(block, root, Vector3.zAxis)
	local shift = 0
	for index, box in boxes do
		if
			index ~= skip
			and box.x * side < x * side - 1
			and math.min(high, box.y + box.high / 2) - math.max(low, box.y - box.high / 2) > SINK
			and math.min(back, box.z + box.deep / 2) - math.max(front, box.z - box.deep / 2) > SINK
		then
			local face = box.x * side + box.wide / 2
			local before = if was then math.max(face - was, 0) else 0
			shift = math.max(shift, face - inner - math.max(before, SINK))
		end
	end
	return shift * side
end

-- Nothing if the part moves a mech, or the copy has nowhere to put it.
function FilmEquip.put(actor: FilmMechs.Actor, id: string, isLight: boolean): Held?
	local root = actor.model.PrimaryPart
	if not root then
		return nil
	end
	local blocks: { BasePart } = {}
	local boxes: { FilmSwap.Box } = {}
	for _, block in actor.model:GetChildren() do
		if block:IsA("BasePart") and Parts.list[block.Name] then
			local at = root.CFrame:ToObjectSpace(block.CFrame)
			table.insert(blocks, block)
			table.insert(boxes, {
				id = block.Name,
				x = at.X,
				y = at.Y,
				z = at.Z,
				wide = 2 * half(at, block.Size, Vector3.xAxis),
				high = 2 * half(at, block.Size, Vector3.yAxis),
				deep = 2 * half(at, block.Size, Vector3.zAxis),
			})
		end
	end
	local index, isReplaced = FilmSwap.choose(boxes, id)
	if not index then
		return nil
	end
	local under, box = blocks[index], boxes[index]
	local at = root.CFrame:ToObjectSpace(under.CFrame)

	-- `out` points away from what holds the new part, and `contact` is where the two touch, both seen from the root.
	local out = Vector3.yAxis
	local contact = Vector3.new(
		math.clamp(0, box.x - box.wide / 2, box.x + box.wide / 2),
		box.y + box.high / 2,
		math.clamp(0, box.z - box.deep / 2, box.z + box.deep / 2)
	)
	local turned: CFrame? = nil
	local dips = 0
	-- How close to the middle of the mech the old part reached.
	local was: number? = nil
	if isReplaced then
		local mount = Parts.list[under.Name].mount
		if mount then
			out = -at:VectorToWorldSpace(SIDES[mount])
		end
		contact = at.Position - out * half(at, under.Size, out)
		-- How far the old part's model reached into what holds it. The new one may reach as far.
		dips = math.max(past(under, root.CFrame * contact, root.CFrame:VectorToWorldSpace(-out)), 0)
		was = -edge(under, root, -Vector3.xAxis * math.sign(at.X))
		if Parts.jobs[under.Name] == Parts.jobs[id] then
			turned = at.Rotation
		end
		under:Destroy()
	end

	local facing = turned or forward(id, out)
	local size = Parts.list[id].size
	local deep = half(facing, Vector3.new(size[1], size[2], size[3]), out)
	-- Made as on a mech that stands upright at the world's middle, so that it stands the right way up, then moved to the copy.
	local shown = FilmKit.part(id, CFrame.new(contact + out * deep) * facing, isLight)
	local block = shown.block
	local lift = math.max(past(block, contact, -out) - dips, 0)
	shown.model:PivotTo(root.CFrame * (CFrame.new(contact + out * (deep + lift)) * facing))
	-- Only on top or underneath. On a side of the mech, the side is where it was mounted.
	local shift = if math.abs(out.X) < 0.5 then aside(block, root, boxes, if isReplaced then index else nil, was) else 0
	local mount = CFrame.new(contact + out * (deep + lift) + Vector3.xAxis * shift) * facing

	-- It rides on the body like the other guns, which bounces with every step.
	local body = root:FindFirstChild("Body")
	local carrier = if body and body:IsA("BasePart") then body else root
	local front = past(block, block.Position, block.CFrame.LookVector)
	shown.model:PivotTo(carrier.CFrame * mount)
	-- Without weight, so the force that holds the copy up still fits. It hangs in a model of its own, where the modules that
	-- turn guns and add effects to mechs don't look.
	local all = shown.model:GetDescendants()
	for _, item in all do
		if item:IsA("BasePart") then
			item.Anchored, item.Massless = false, true
			item.CanCollide, item.CanTouch, item.CanQuery = false, false, false
		end
	end
	local joint = Instance.new("Weld")
	joint.Name = "FilmJoint"
	joint.Part0, joint.Part1, joint.C0 = carrier, block, mount
	joint.Parent = block
	shown.model.Name = "FilmEquip"
	shown.model.Parent = actor.model

	local skin = block:FindFirstChild("SkinJoint")
	local pivot = if skin and skin:IsA("Weld") then skin else nil
	local turn = CFrame.identity
	local away = CFrame.identity

	local function hold()
		local middle = CFrame.new(mount.Position + away.Position) * away.Rotation * mount.Rotation
		-- A part without a model of its own turns and kicks as a whole.
		joint.C0 = if pivot then middle else middle * turn
	end
	local function topOf(stand: CFrame, target: Vector3): Vector3
		return Barrel.facing(block, block.CFrame * (stand * mount):Inverse() * target).UpVector
	end
	local function aim(target: Vector3?, back: number, top: Vector3?)
		local goal = target or block.CFrame * Vector3.new(0, 0, -100)
		turn = Barrel.facing(block, goal, top) * CFrame.new(0, 0, back)
		if pivot then
			pivot.C0 = turn
		else
			-- Measured from where it sits, not from how it is turned now.
			local rest = carrier.CFrame * mount
			local way = rest:PointToObjectSpace(goal)
			turn = (if way.Magnitude > 1e-3 then CFrame.lookAt(Vector3.zero, way) else CFrame.identity)
				* CFrame.new(0, 0, back)
			hold()
		end
	end
	local function muzzle(): CFrame
		local frame = if pivot then carrier.CFrame * joint.C0 * pivot.C0 else carrier.CFrame * joint.C0
		return frame * CFrame.new(0, 0, -front)
	end
	local function slide(offset: CFrame)
		away = offset
		hold()
	end
	-- What it hides, and how each piece of it was before.
	local faded: { [BasePart]: number } = {}
	local stopped: { [ParticleEmitter | Beam | Trail | Light]: boolean } = {}
	local function alone(isAlone: boolean)
		for item, before in faded do
			item.LocalTransparencyModifier = before
		end
		for item, wasOn in stopped do
			item.Enabled = wasOn
		end
		table.clear(faded)
		table.clear(stopped)
		for _, other in if isAlone then blocks else {} do
			local kind = Parts.list[other.Name].kind
			if other.Parent == nil or kind == "Structure" or kind == "Movement" then
				continue
			end
			local pieces = other:GetDescendants()
			table.insert(pieces, other)
			for _, item in pieces do
				if item:IsA("BasePart") then
					faded[item] = item.LocalTransparencyModifier
					item.LocalTransparencyModifier = 1
				elseif item:IsA("ParticleEmitter") or item:IsA("Beam") or item:IsA("Trail") or item:IsA("Light") then
					stopped[item] = item.Enabled
					item.Enabled = false
				end
			end
		end
	end
	local function destroy()
		shown.model:Destroy()
	end
	aim(nil, 0)

	return {
		block = block,
		mount = mount,
		muzzle = muzzle,
		size = shown.size,
		play = shown.play,
		aim = aim,
		topOf = topOf,
		slide = slide,
		alone = alone,
		destroy = destroy,
	}
end

return FilmEquip
