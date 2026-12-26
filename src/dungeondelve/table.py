"""The table both modes are played on, described: :data:`TABLE` (no toolkit).

One simple table of our own, inspired by the space pinball of the Minesweeper era but not a copy:
a tall table with a plunger lane down the right, three pop bumpers at the top, a bank of three
targets on the left, two slingshots above the flippers, and a drain between them. The engine plays
the ball on it (:class:`ballkit.pinball.PinballGame`), and each mode says what its parts are worth.
"""

from __future__ import annotations

from arcadekit.collide import Wall
from arcadekit.vector import Vec
from ballkit.plunger import Plunger
from ballkit.tables import Bank, Bumper, Gate, Pair, Sling, Table, curve

WIDTH, HEIGHT = 20.0, 36.0
BOUNCE = 0.6  # how lively the walls are
LANE_X, LANE_TOP = 18.5, 9.0  # the plunger lane's inner wall
MIDDLE = LANE_X / 2
CORNER = 5.0  # how far round the top corners are
SLOPE_TOP = 26.0  # where the slopes down to the flippers start
NOTE_Y = 18.5  # how far down what the game says shows

FLIPPERS = Pair(Vec(MIDDLE, 30.5), spread=4.2, length=3.2)
SLING = Sling(Vec(2.0, 21.5), Vec(2.0, 25.0), Vec(4.0, 26.6), bounce=BOUNCE)


def _wall(a: Vec, b: Vec) -> Wall:
    return Wall(a, b, bounce=BOUNCE)


TABLE = Table(
    WIDTH,
    HEIGHT,
    walls=(
        _wall(Vec(0, SLOPE_TOP), Vec(0, CORNER)),
        *curve(Vec(CORNER, CORNER), CORNER, 180, 270, bounce=BOUNCE),
        _wall(Vec(CORNER, 0), Vec(WIDTH - CORNER, 0)),
        *curve(Vec(WIDTH - CORNER, CORNER), CORNER, 270, 360, bounce=BOUNCE),
        _wall(Vec(WIDTH, CORNER), Vec(WIDTH, HEIGHT)),
        _wall(Vec(LANE_X, LANE_TOP), Vec(LANE_X, HEIGHT)),
        _wall(Vec(0, SLOPE_TOP), FLIPPERS.pivot(1)),
        _wall(Vec(LANE_X, SLOPE_TOP), FLIPPERS.pivot(-1)),
    ),
    plunger=Plunger(LANE_X, WIDTH, 34.5),
    pairs=(FLIPPERS,),
    bumpers=(
        Bumper(Vec(6.2, 9.5), 1.2),
        Bumper(Vec(12.3, 9.5), 1.2),
        Bumper(Vec(MIDDLE, 13.0), 1.2),
    ),
    slings=(SLING, SLING.mirrored(MIDDLE)),
    banks=(Bank.column(0.0, (13.0, 15.0, 17.0), 0.6, 1.4, bounce=BOUNCE),),
    gates=(Gate(Vec(LANE_X, LANE_TOP), Vec(WIDTH, LANE_TOP - 1.2), bounce=BOUNCE),),
)
