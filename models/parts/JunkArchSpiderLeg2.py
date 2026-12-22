"""Drainpipe: two odd pipes in mustard and rust, with green collars."""

from kit import spiderleg2

GRADE = "Junk"
COLORS = ("#a8883e", "#7c4632", "#5c7a66", "#17191c", "#3c2a20")


def build():
    return spiderleg2.high("JunkArchSpiderLeg2", 1, 2)
