"""Rebar Crawler: rust brown and faded green, mismatched and worn."""

from kit import spiderleg

GRADE = "Junk"
COLORS = ("#6f4836", "#6a7565", "#c48b49", "#17191d", "#8d8f92")


def build():
    return spiderleg.hooked("JunkSpiderLeg", 1)
