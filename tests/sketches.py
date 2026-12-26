"""A sketch that notes what's drawn on it, for the tests and ``tools/scenes.py``."""

from __future__ import annotations

from typing import Any

from sketchkit.palette import Palette

from dungeondelve.palette import LIGHT


class Recorder:
    """Notes each thing it's asked to draw; its pixels and points are the game's own units."""

    def __init__(self, colours: Palette = LIGHT) -> None:
        self.colours = colours
        self.marks: list[tuple[str, tuple[Any, ...], dict[str, Any]]] = []

    def __getattr__(self, name: str) -> Any:
        def mark(*args: Any, **how: Any) -> None:
            self.marks.append((name, args, how))

        return mark

    def pixels(self, units: float) -> float:
        return units

    def points(self, units: float) -> float:
        return units

    def named(self, name: str) -> list[tuple[Any, ...]]:
        return [args for kind, args, _ in self.marks if kind == name]

    def how(self, name: str) -> list[dict[str, Any]]:
        return [how for kind, _, how in self.marks if kind == name]

    def words(self) -> list[str]:
        return [args[2] for args in self.named("text")]
