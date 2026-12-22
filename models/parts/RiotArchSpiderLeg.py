"""Riot Hook: midnight blue and grey with a red band."""

from kit import spiderleg

GRADE = "Riot"
COLORS = ("#26303c", "#6f7b86", "#d9472b", "#17191d", "#8d8f92")


def build():
    return spiderleg.high("RiotArchSpiderLeg", 4)
