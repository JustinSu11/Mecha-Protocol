--!strict
-- Finds hangar docks that hide or block a way in. `lune run check` runs it on docs/maps/hangar-layout.json, a list of
-- what stands where in the shared place, so export that file again after every change to the ring.
--
-- Justin on 2026-12-21: "Some docks are in front of practice arena entrances which don't make sense". Until then the
-- checks only tried whether a mech fits through the door. The numbers are Claude's choice.
local Entrances = {}

-- A dock and everything on it stays this far from the sides of a doorway, in studs.
Entrances.CLEAR = 150
-- Someone on the walkway sees the middle of the doorway from this far away, from both sides. A mech walks 60 studs a
-- second, so that is about 8 seconds ahead.
Entrances.SEEN = 480
-- Only things this tall hide a doorway from a mech.
local TALL = 40
local STEP = 20

-- All seen from the middle of the ring: `across` along the wall of the doorway's bay, and `out` away from the middle.
export type Box = { name: string, left: number, right: number, near: number, far: number, tall: number }
export type Door = { name: string, left: number, right: number, out: number }

-- Whether the straight line from (x, z) to (toX, toZ) goes through a box.
local function crosses(box: Box, x: number, z: number, toX: number, toZ: number): boolean
	local from, to = 0, 1
	for _, side in { { x, toX - x, box.left, box.right }, { z, toZ - z, box.near, box.far } } do
		local start, move, low, high = side[1], side[2], side[3], side[4]
		if math.abs(move) < 1e-6 then
			if start < low or start > high then
				return false
			end
		else
			local a, b = (low - start) / move, (high - start) / move
			from, to = math.max(from, math.min(a, b)), math.min(to, math.max(a, b))
		end
	end
	return from < to
end

-- What is wrong with a doorway, in plain words. `boxes` is what stands around it, with a mech parked on every dock, and
-- `walkway` how far the walkway is from the middle of the ring.
function Entrances.problems(door: Door, boxes: { Box }, walkway: number): { string }
	local found: { string } = {}
	local closest: Box?, gap = nil, Entrances.CLEAR
	for _, box in boxes do
		local beside = math.max(door.left - box.right, box.left - door.right)
		if beside < gap then
			closest, gap = box, beside
		end
	end
	if closest then
		table.insert(
			found,
			if gap <= 0
				then `{closest.name} stands in front of {door.name}`
				else `{closest.name} is only {math.floor(gap)} studs beside {door.name}`
		)
	end
	local middle = (door.left + door.right) / 2
	local start = math.asin(middle / walkway)
	for _, way in { -1, 1 } do
		for away = 0, Entrances.SEEN, STEP do
			local angle = start + way * away / walkway
			local x, z = math.sin(angle) * walkway, math.cos(angle) * walkway
			local hider: Box? = nil
			for _, box in boxes do
				if box.tall >= TALL and crosses(box, x, z, middle, door.out) then
					hider = box
					break
				end
			end
			if hider then
				table.insert(found, `{hider.name} hides {door.name} from {away} studs away on the walkway`)
				break
			end
		end
	end
	return found
end

return Entrances
