"""Warband Crawler: banner red over near black, with pink-red seams."""

from kit import spiderleg

GRADE = "Warlord"
COLORS = ("#602532", "#37303a", "#c49d5e", "#17191d", "#8d8f92")
GLOW = "#ff2f86"


def build():
    return spiderleg.hooked("WarlordSpiderLeg", 7)
