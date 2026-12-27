--!strict
-- The soft dark patch under a mech that is too far away for a shadow of its own. Roblox stops drawing shadows about 500 studs from
-- the camera (measured in Studio on 2026-12-26), so a mech on the next hill looked pasted onto the sand. Looks only:
-- src/client/FarShadows.luau lays the patches down.
local FarShadow = {}

-- The patch comes in between these two distances from the camera, in studs, before Roblox's own shadow ends.
local FROM, FULL = 380, 480
-- How much of the ground's light it takes in its middle. Beside a big object the ground is at most 0.65 times as bright as open sand,
-- and this is a little more, because Roblox adds up light and not the numbers of a picture.
FarShadow.DARK = 0.58
-- The picture (Ember) is evenly dark out to this share of its width, and then fades out to its edge.
FarShadow.CORE = 0.3
-- A mech this far over the ground, in studs, has none any more. Close to the ground it has all of it.
local HIGH = 500
-- A flat patch follows the ground up to this slope, as a rise for each stud. At a cliff's edge it lies as the ground in its middle does.
local STEEP = 0.8
-- So far over the highest ground under it, in studs, because Roblox draws the ground up to 2 studs over what a ray hits.
local OVER = 2.5
-- A part of Roblox can't be longer.
local LONGEST = 2048

-- How much of a patch shows, from 0 to 1, for a mech this far from the camera and with its feet this far over the ground.
function FarShadow.strength(distance: number, above: number): number
	local near = math.clamp((distance - FROM) / (FULL - FROM), 0, 1)
	return near * math.clamp(1 - above / HIGH, 0, 1)
end

-- How wide the picture is across the light and along it. `size` is the box around the mech and `sun` points to the sun. The dark
-- part is as wide as the mech, and as long as the mech with the shadow of its height behind it.
function FarShadow.size(size: Vector3, sun: Vector3): (number, number)
	local wide = (size.X + size.Z) / 2
	local reach = size.Y * math.sqrt(sun.X ^ 2 + sun.Z ^ 2) / math.max(sun.Y, 0.3)
	return math.min(wide / FarShadow.CORE, LONGEST), math.min((wide + reach) / FarShadow.CORE, LONGEST)
end

-- Where the patch lies and which way is up from it. `middle` is the ground under its middle with the way up from there, and the
-- other four are the ground before, behind, left and right of it, or nil where there is none.
function FarShadow.lie(
	middle: Vector3,
	normal: Vector3,
	ahead: Vector3?,
	behind: Vector3?,
	left: Vector3?,
	right: Vector3?
): (Vector3, Vector3)
	if not (ahead and behind and left and right) then
		return middle + normal * OVER, normal
	end
	local around = { ahead, behind, left, right }
	for _, spot in around do
		local way = spot - middle
		if math.abs(way.Y) > STEEP * math.sqrt(way.X ^ 2 + way.Z ^ 2) then
			return middle + normal * OVER, normal
		end
	end
	local up = (ahead - behind):Cross(left - right).Unit
	if up.Y < 0 then
		up = -up
	end
	-- Over the highest of the five, or a bump cuts a hole into the shadow.
	local over = 0
	for _, spot in around do
		over = math.max(over, (spot - middle):Dot(up))
	end
	return middle + up * (over + OVER), up
end

return FarShadow
