"""Hubcap Crawler: two chrome-grey discs with yellow hubs."""

from kit import spiderleg2

GRADE = "Street"
COLORS = ("#8c929a", "#5a4878", "#d0a03c", "#17191c", "#55524d")


def build():
    return spiderleg2.hooked("StreetSpiderLeg3", 3, 3)
