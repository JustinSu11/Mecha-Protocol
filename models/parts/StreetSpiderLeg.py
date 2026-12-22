"""Alley Crawler: washed blue and grey with cream marks."""

from kit import spiderleg

GRADE = "Street"
COLORS = ("#326586", "#53606a", "#e9d79c", "#17191d", "#8d8f92")


def build():
    return spiderleg.hooked("StreetSpiderLeg", 3)
