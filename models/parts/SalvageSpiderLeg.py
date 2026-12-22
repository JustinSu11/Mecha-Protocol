"""Rake Crawler: farm green with bare steel and straw yellow."""

from kit import spiderleg

GRADE = "Salvage"
COLORS = ("#527358", "#898879", "#e2af58", "#17191d", "#8d8f92")


def build():
    return spiderleg.hooked("SalvageSpiderLeg", 2)
