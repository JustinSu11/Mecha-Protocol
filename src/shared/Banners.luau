--!strict
-- Kill banners: what a player sees behind the name of whoever destroyed their mech. Looks only. See "Small items" in
-- docs/DESIGN.md.
local Banners = {}

export type Banner = { id: string, name: string }

Banners.list = {
	{ id = "Wreck", name = "Wreck banner" },
} :: { Banner }

Banners.byId = {} :: { [string]: Banner }
for _, banner in Banners.list do
	Banners.byId[banner.id] = banner
end

-- The banner a player shows, or nothing for the plain plate. `owned` reads one entry of their extras.
function Banners.shown(owned: (key: string) -> unknown): string?
	for _, banner in Banners.list do
		local count = owned(`Banner{banner.id}`)
		if type(count) == "number" and count > 0 then
			return banner.id
		end
	end
	return nil
end

return Banners
