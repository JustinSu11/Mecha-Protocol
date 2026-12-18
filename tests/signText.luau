--!strict
local SignText = require("../src/server/SignText")

assert(SignText.number(7) == "07" and SignText.number(32) == "32" and SignText.number("Bay11") == "11")
assert(SignText.number("Bay") == nil and SignText.number(nil) == nil and SignText.number(true) == nil)
assert(SignText.add("EXIT", "11") == "EXIT   /   11")
assert(SignText.add("P R A C T I C E", "02") == "P R A C T I C E    /    02")
print("ok: numbers from slots and bays, and both kinds of sign")
