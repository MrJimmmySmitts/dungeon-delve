"""The game's colours: a light and a dark theme, torchlight orange on each.

The :class:`~sketchkit.palette.Palette` they fill in is sketchkit's; the drawing
uses only the theme's colours, so an app's own palette draws it as well.
"""

from __future__ import annotations

from sketchkit.palette import Palette

LIGHT = Palette(
    name="light",
    bg="#EEF1F7",
    surface="#FFFFFF",
    raised="#FFFFFF",
    field="#F5F7FB",
    track="#E9EDF4",
    border="#DDE2EB",
    shadow="#DADFEA",
    text="#0D1117",
    muted="#5B6474",
    faint="#9AA2B1",
    hover="#F1F4FE",
    primary="#C2410C",
    primary_hover="#9A3412",
    on_primary="#FFFFFF",
    primary_soft="#FDEBDD",
    green="#047857",
    amber="#B45309",
    purple="#6D28D9",
    red="#DC2626",
)
DARK = Palette(
    name="dark",
    bg="#0D1117",
    surface="#161B22",
    raised="#222A35",
    field="#0F141B",
    track="#0F141B",
    border="#2A313B",
    shadow="#07090C",
    text="#E6EDF3",
    muted="#8B949E",
    faint="#4F5866",
    hover="#1D2533",
    primary="#F97316",
    primary_hover="#FB923C",
    on_primary="#FFFFFF",
    primary_soft="#3A2312",
    green="#10B981",
    amber="#F59E0B",
    purple="#8B5CF6",
    red="#EF4444",
)
