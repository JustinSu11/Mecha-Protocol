"""Builds the preview of a remade part for the browser: python models/kit/preview.py <part ID> <out folder>"""

import importlib
import os
import sys

import bpy  # noqa: F401  (bmesh and mathutils are only there after it)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    name, out = sys.argv[1:3]
    part = importlib.import_module(f"parts.{name}").build()
    part.preview(os.path.abspath(out))
