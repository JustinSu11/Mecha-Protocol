"""Picket Crawler: dark riot blue and steel with a yellow band."""

from kit import spiderleg

GRADE = "Riot"
COLORS = ("#414759", "#737e89", "#e6bb43", "#17191d", "#8d8f92")


def build():
    return spiderleg.hooked("RiotSpiderLeg", 4)
