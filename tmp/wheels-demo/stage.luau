-- The shape of the demo's ground. X and Z are measured from ORIGIN. The hills lie at negative Z and the flat yard behind.
local Stage = {}
Stage.ORIGIN = Vector3.new(0, 2000, 0)
Stage.LOW, Stage.HIGH = Vector3.new(-512, -32, -704), Vector3.new(512, 96, 704)
Stage.PILOTS = Stage.ORIGIN + Vector3.new(-300, 1, 500)
Stage.PILOT_GAP = 4.5

local function smooth(from: number, to: number, value: number): number
	local share = math.clamp((value - from) / (to - from), 0, 1)
	return share * share * (3 - 2 * share)
end

function Stage.height(x: number, z: number): number
	local s = -z
	local u = math.abs(x) - 90
	local hills = smooth(20, 90, s) * (1 - smooth(560, 640, s))
	local ramp = 38 * (smooth(60, 270, s) - smooth(330, 540, s))
	local across = 0.16 * math.clamp(u, -90, 90)
	local bumps = 3 * math.sin(s / 21) * math.cos(u / 15) + 1.2 * math.sin(s / 11 + u / 9)
	-- Low banks around the yard, so the edge of the stage doesn't show.
	local far = math.max(math.abs(x) - 380, s - 600, z - 600)
	return ramp + hills * (across + bumps) + 40 * smooth(0, 110, far)
end

return Stage
