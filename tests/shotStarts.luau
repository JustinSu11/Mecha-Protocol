-- The line of a shot starts at the gun, the nose or the nozzle that players see. In the Studio test of 2026-12-22 the drones shot from
-- the front of their body, more than 3 studs above the gun that hangs under it, because their models didn't mark the spot.
local fs = require("@lune/fs")
local Parts = require("../src/shared/Parts")

local JOBS = { Missile = 11, Seeker = 6, RepairBeam = 6, Drone = 11 }

local marked = { Missile = 0, Seeker = 0, RepairBeam = 0, Drone = 0 }
for _, file in fs.readDir("models/parts") do
	local id = string.gsub(file, "%.py$", "")
	local job = Parts.jobs[id]
	if not JOBS[job] then
		continue
	end
	-- Blender counts x to the right, y to the front and z up.
	local script = fs.readFile(`models/parts/{file}`)
	local x, y, z = string.match(script, "\nMUZZLE = %(([%-%d%.]+), ([%-%d%.]+), ([%-%d%.]+)%)\n")
	local across, ahead, up = tonumber(x), tonumber(y), tonumber(z)
	if not (across and ahead and up) then
		-- The middle of the front is close enough for the strong seekers and repair beams.
		assert(
			Parts.list[id].grade > 6 and (job == "Seeker" or job == "RepairBeam"),
			`{id} doesn't say where it shoots from`
		)
		continue
	end
	marked[job] += 1
	local size = Parts.list[id].size
	assert(math.abs(across) <= size[1] / 2 and math.abs(up) <= size[2] / 2, `{id} shoots from beside its block`)
	assert(ahead > size[3] / 4 and ahead <= size[3] / 2, `{id} doesn't shoot from its front`)
	assert(job ~= "Drone" or up < -2, `The gun of {id} hangs under its body`)
end
for job, want in JOBS do
	assert(marked[job] == want, `{marked[job]} of {want} models of the job {job} say where they shoot from`)
end
