--!nocheck
-- Test only. Run once in the Edit session, after the setup of BayTrial: dresses bays 21, 22 and 23.
local Box = script.Parent

return function()
	local made = require(Box.make)()
	local said = { made.said }
	for slot, layout in made.layouts do
		table.insert(said, require(Box.bay_look)(workspace.SoloYard, tonumber(slot), layout, made.source, made.looks))
	end
	require(Box.station)(workspace.SoloYard.HangarRing.Docks.Dock22)
	-- The number on the board, as large as in the design.
	workspace:SetAttribute("BayLook", true)
	return table.concat(said, "\n")
end
