--!strict
-- What each Robux product gives. The prices are only on Roblox's side, in the Creator Dashboard.
local Products = {}

-- `id` is a crate or a part, and `count` is how many of it the player gets.
export type Product = { kind: "Crate" | "Part", id: string, count: number }

-- Maps the product IDs from the Creator Dashboard to what they give. Never remove or change a product that was sold:
-- a purchase can still arrive weeks later, when the player comes back.
local list: { [number]: Product } = {}

Products.list = list

return Products
