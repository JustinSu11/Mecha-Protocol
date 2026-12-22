"""Coat Hanger: patched from grey-blue and rusted plates, worn at every edge."""

from kit import spiderleg

GRADE = "Junk"
COLORS = ("#5d6b73", "#8a4f34", "#b8912f", "#17191d", "#8d8f92")


def build():
    return spiderleg.high("JunkArchSpiderLeg", 1)
