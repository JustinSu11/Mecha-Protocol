--!strict
-- The movements copied out of a crate film: cameras, stones and pieces, moment by moment. They come packed in one
-- buffer, and the heads say what lies where in it. Whole numbers are stored as steps from one moment to the next.
local FilmTracks = {}

export type Group = {
	-- The byte where the group starts.
	at: number,
	-- How many moments and how many columns it has.
	n: number,
	w: number,
	-- Set for whole numbers: what one of them is worth. Without it the group holds 32-bit floats.
	k: number?,
}
export type Head = {
	-- When it starts in the film, in seconds, and how many moments a second it has.
	a: number,
	rate: number,
	g: { [string]: Group },
}
export type Heads = {
	-- The names of the crate's joints, in the order of their columns.
	PIV: { string },
	day: Head,
	fall: Head,
	punch: Head,
	wide: Head,
	land: Head,
	lock: Head,
	open: Head,
	rise: Head,
	build: Head,
	m1: Head,
	m2: Head,
	show: Head,
	s_wide: Head,
	s_land: Head,
	s_lock: Head,
	s_rise: Head,
}
export type Track = {
	data: buffer,
	moments: number,
	columns: number,
	scale: number?,
	base: number,
}
export type Shot = {
	a: number,
	rate: number,
	track: { [string]: Track },
}

function FilmTracks.openTrack(blob: buffer, group: Group): Track
	local moments, columns, scale = group.n, group.w, group.k
	if not scale then
		return { data = blob, moments = moments, columns = columns, scale = nil, base = group.at }
	end
	-- The steps lie column by column. Added up, they are laid out moment by moment.
	local out = buffer.create(moments * columns * 2)
	for column = 0, columns - 1 do
		local at, sum = group.at + column * moments * 2, 0
		for moment = 0, moments - 1 do
			sum = (sum + buffer.readi16(blob, at + moment * 2) + 32768) % 65536 - 32768
			buffer.writei16(out, (moment * columns + column) * 2, sum)
		end
	end
	return { data = out, moments = moments, columns = columns, scale = scale, base = 0 }
end

local function openShot(blob: buffer, head: Head): Shot
	local track: { [string]: Track } = {}
	for name, group in head.g do
		track[name] = FilmTracks.openTrack(blob, group)
	end
	return { a = head.a, rate = head.rate, track = track }
end

function FilmTracks.openAll(blob: buffer, heads: Heads): { [string]: Shot }
	return {
		day = openShot(blob, heads.day),
		fall = openShot(blob, heads.fall),
		punch = openShot(blob, heads.punch),
		wide = openShot(blob, heads.wide),
		land = openShot(blob, heads.land),
		lock = openShot(blob, heads.lock),
		open = openShot(blob, heads.open),
		rise = openShot(blob, heads.rise),
		build = openShot(blob, heads.build),
		m1 = openShot(blob, heads.m1),
		m2 = openShot(blob, heads.m2),
		show = openShot(blob, heads.show),
		s_wide = openShot(blob, heads.s_wide),
		s_land = openShot(blob, heads.s_land),
		s_lock = openShot(blob, heads.s_lock),
		s_rise = openShot(blob, heads.s_rise),
	}
end

-- One stored number. Moments and columns count from 0.
function FilmTracks.get(track: Track, moment: number, column: number): number
	local index = moment * track.columns + column
	local scale = track.scale
	if scale then
		return buffer.readi16(track.data, index * 2) * scale
	end
	return buffer.readf32(track.data, track.base + index * 4)
end

-- In between two moments.
function FilmTracks.at(track: Track, x: number, column: number): number
	local i = math.clamp(x // 1, 0, track.moments - 1)
	local j = math.min(i + 1, track.moments - 1)
	local from = FilmTracks.get(track, i, column)
	return from + (FilmTracks.get(track, j, column) - from) * math.clamp(x - i, 0, 1)
end

function FilmTracks.vec(track: Track, x: number, column: number): Vector3
	local at = FilmTracks.at
	return Vector3.new(at(track, x, column), at(track, x, column + 1), at(track, x, column + 2))
end

-- The four numbers of a turn, as a quaternion.
function FilmTracks.turn(track: Track, x: number, column: number): (number, number, number, number)
	local at = FilmTracks.at
	return at(track, x, column), at(track, x, column + 1), at(track, x, column + 2), at(track, x, column + 3)
end

function FilmTracks.pose(place: Vector3, qx: number, qy: number, qz: number, qw: number): CFrame
	return CFrame.new(place.X, place.Y, place.Z, qx, qy, qz, qw)
end

return FilmTracks
