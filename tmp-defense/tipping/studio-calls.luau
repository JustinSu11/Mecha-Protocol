-- Not a script to run as a whole. These are the lines I ran by hand in the Studio command tool, copied from the log
-- of the session (camera and picture lines left out). The mechs themselves are built and steered by MechTest.luau
-- with the edits in mk2.luau.

-- Package 8, on the server, before walking: every mech with a skating leg skates.
for _, m in workspace.Mechs:GetChildren() do for _, b in m:GetChildren() do if b.Name:find("SkateLeg") then m:SetAttribute("Skating", true) end end end

-- Packages 8 and 91/92, on the server: start and stop of the circle.
workspace:SetAttribute("Walk", true)
workspace:SetAttribute("Walk", nil)
