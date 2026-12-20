--!strict
-- Moves the beams of effects that need more than particles can do. A template asks for one with the text attribute
-- `Motion`. Everything is worked out from how the template was made, so nothing drifts.
local WakeMotion = {}

-- `time` is in seconds since the effect started. `eye` is where the camera is, seen from the effect.
export type Motion = (time: number, eye: Vector3) -> ()
-- A beam and how it was made.
type Strand = {
	beam: Beam,
	from: Attachment,
	to: Attachment,
	fromRest: CFrame,
	toRest: CFrame,
	curve0: number,
	curve1: number,
	width0: number,
	width1: number,
}

-- The ratchet, the compass, the fan and the cycle start over after this long, in seconds.
local LOOP = 3
-- Where the hour marks of the clock are on its wheel, in studs from the middle: out to the side, and from the axle.
local FACE, RADIUS = 4.986, 7.08
-- How many hours each beam of the clock covers.
local HOURS = 3

local function number(item: Instance, name: string): number
	local value = item:GetAttribute(name)
	return if typeof(value) == "number" then value else 0
end

-- What hides the first hours of a quarter. The beams of the clock are covers: see-through until an hour goes out.
local covers: { NumberSequence } = {}
for hidden = 0, HOURS do
	local keys = { NumberSequenceKeypoint.new(0, if hidden == 0 then 1 else 0) }
	if hidden > 0 and hidden < HOURS then
		table.insert(keys, NumberSequenceKeypoint.new(hidden / HOURS - 0.003, 0))
		table.insert(keys, NumberSequenceKeypoint.new(hidden / HOURS + 0.003, 1))
	end
	table.insert(keys, NumberSequenceKeypoint.new(1, if hidden == HOURS then 0 else 1))
	covers[hidden] = NumberSequence.new(keys)
end

type Maker = (strands: { Strand }, isShown: (beam: Beam) -> boolean) -> Motion
local makers: { [string]: Maker } = {}

-- Oracle: the broken rings turn at their own speeds, and the eye looks around.
function makers.Oracle(strands: { Strand }): Motion
	return function(time: number)
		local look = CFrame.new(0.74 * math.sin(0.82 * time), 0.52 * math.sin(1.37 * time), 0)
		for _, strand in strands do
			local speed = number(strand.beam, "AngularSpeed")
			local move = if speed == 0 then look else CFrame.Angles(0, 0, speed * time)
			strand.from.CFrame = move * strand.fromRest
			strand.to.CFrame = move * strand.toRest
		end
	end
end

-- Wheel of Endings: the hours go out one after the other, on the side of the wheel that faces the camera.
function makers.Clock(strands: { Strand }): Motion
	local function spot(tip: Attachment, side: number): CFrame
		local phase = number(tip, "Phase")
		local up = Vector3.new(0, math.cos(phase), -side * math.sin(phase))
		local right = Vector3.new(0, -math.sin(phase), -side * math.cos(phase))
		return CFrame.fromMatrix(Vector3.new(side * FACE, 0, 0) + up * RADIUS, right, up)
	end
	local shownSide = 0
	local shownHours: { [Strand]: number } = {}
	return function(time: number, eye: Vector3)
		local side = if eye.X < 0 then -1 else 1
		local out = math.floor(4 * time) % 13
		for _, strand in strands do
			if side ~= shownSide then
				strand.from.CFrame = spot(strand.from, side)
				strand.to.CFrame = spot(strand.to, side)
			end
			local hidden = math.clamp(out - number(strand.beam, "FirstHour") + 1, 0, HOURS)
			if shownHours[strand] ~= hidden then
				shownHours[strand] = hidden
				strand.beam.Transparency = covers[hidden]
			end
		end
		shownSide = side
	end
end

-- It closes in steps, like a ratchet, and springs open again.
function makers.Ratchet(strands: { Strand }, isShown: (beam: Beam) -> boolean): Motion
	-- The step that each strand shows. Between two steps, and while it is hidden, there is nothing to change.
	local shows: { [Strand]: number } = {}
	return function(time: number)
		local scale = 1 + 0.028 * (4 - math.min(4, math.floor(time % LOOP % 1.5 / 0.22)))
		for _, strand in strands do
			if shows[strand] == scale or not isShown(strand.beam) then
				continue
			end
			shows[strand] = scale
			strand.from.CFrame = strand.fromRest.Rotation + strand.fromRest.Position * scale
			strand.to.CFrame = strand.toRest.Rotation + strand.toRest.Position * scale
			strand.beam.CurveSize0, strand.beam.CurveSize1 = strand.curve0 * scale, strand.curve1 * scale
		end
	end
end

-- War Compass: the needle swings wildly, then stops and trembles.
function makers.Compass(strands: { Strand }): Motion
	return function(time: number)
		local t = time % LOOP
		local swing = 1.57 * math.sin(10 * t) * math.exp(-1.54 * t)
		local tremble = 0.075 * math.sin(28 * t) * math.sin(math.pi * t / LOOP) ^ 2
		local turn = CFrame.Angles(0, swing + tremble, 0)
		for _, strand in strands do
			strand.from.CFrame = turn * strand.fromRest
			strand.to.CFrame = turn * strand.toRest
		end
	end
end

-- The ribs open one by one, then all of them fade to thin lines.
function makers.Fan(strands: { Strand }, isShown: (beam: Beam) -> boolean): Motion
	return function(time: number)
		local t = time % LOOP
		local open = math.min(5, 1 + math.floor(t / 0.24))
		local width = math.clamp(1 - (t - 1.92) * 0.9, 0.07, 1)
		for _, strand in strands do
			strand.beam.Enabled = isShown(strand.beam) and number(strand.beam, "Rib") < open
			strand.beam.Width0, strand.beam.Width1 = strand.width0 * width, strand.width1 * width
		end
	end
end

-- For every effect that only has to loop. Each beam can pulse, go around and drop, in its own time: `Pulse` and `Turns`
-- are how often it does so in one loop, `Phase` is where its pulse starts, and `Drop` is how far it sinks in studs.
function makers.Cycle(strands: { Strand }, isShown: (beam: Beam) -> boolean): Motion
	type Cycle = { strand: Strand, pulse: number?, phase: number, turns: number, drop: number }
	local cycles: { Cycle } = {}
	for _, strand in strands do
		local pulse = strand.beam:GetAttribute("Pulse")
		local cycle = {
			strand = strand,
			pulse = if typeof(pulse) == "number" then pulse else nil,
			phase = number(strand.beam, "Phase"),
			turns = number(strand.beam, "Turns"),
			drop = number(strand.beam, "Drop"),
		}
		if isShown(strand.beam) and (cycle.pulse or cycle.turns ~= 0) then
			table.insert(cycles, cycle)
		end
	end
	return function(time: number)
		local u = 2 * math.pi * (time % LOOP) / LOOP
		for _, cycle in cycles do
			local strand, pulse = cycle.strand, cycle.pulse
			local strength = if pulse then ((1 + math.cos(u * pulse + cycle.phase)) / 2) ^ 2 else 1
			if pulse then
				local width = 0.18 + 0.82 * strength
				strand.beam.Width0, strand.beam.Width1 = strand.width0 * width, strand.width1 * width
			end
			if cycle.turns ~= 0 or cycle.drop ~= 0 then
				local move = CFrame.new(0, -cycle.drop * (1 - strength), 0) * CFrame.Angles(0, u * cycle.turns, 0)
				strand.from.CFrame = move * strand.fromRest
				strand.to.CFrame = move * strand.toRest
			end
		end
	end
end

-- Returns what moves this copy of a template, or nothing if it doesn't ask for a motion. `isShown` says which beams
-- show at all: phones and distant mechs show fewer.
function WakeMotion.of(wake: Instance, isShown: (beam: Beam) -> boolean): Motion?
	local name = wake:GetAttribute("Motion")
	local make = if typeof(name) == "string" then makers[name] else nil
	if not make then
		return nil
	end
	local strands: { Strand } = {}
	for _, beam in wake:GetChildren() do
		if not beam:IsA("Beam") then
			continue
		end
		local from, to = beam.Attachment0, beam.Attachment1
		if from and to then
			table.insert(strands, {
				beam = beam,
				from = from,
				to = to,
				fromRest = from.CFrame,
				toRest = to.CFrame,
				curve0 = beam.CurveSize0,
				curve1 = beam.CurveSize1,
				width0 = beam.Width0,
				width1 = beam.Width1,
			})
		end
	end
	return make(strands, isShown)
end

return WakeMotion
