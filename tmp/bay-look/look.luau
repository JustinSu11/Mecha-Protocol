--!nocheck
-- Test only. Run once in the Edit session: builds the whole new hangar with the pieces in memory, as setup.luau of tmp/giant-ring
-- does with the uploaded ones.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Box = script.Parent

return function()
	local began = os.clock()
	local made = require(Box.make)()
	local Trial = ReplicatedStorage.RingTrial
	local yard = workspace.SoloYard
	local said = require(Trial.giant_ring)(yard, {
		bay = require(Trial.giant_bay),
		practice = require(Trial.giant_practice),
		dock = require(Trial.dock),
		meshes = require(Trial.dock_meshes),
		ids = made.ids,
		plan = require(ReplicatedStorage.Shared.DockPlan),
		dress = require(Trial.bay_look)(require(Trial.bay_pieces), made.ids),
	})
	return table.concat(
		{ made.said, said, require(Trial.giant_outside)(yard), `{math.round(os.clock() - began)} s in all` },
		"\n"
	)
end
