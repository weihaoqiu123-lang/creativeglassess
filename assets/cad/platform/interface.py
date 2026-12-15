"""Shared M-size quick-change interface. Units: millimetres.

X is left/right, Y is up, and negative Z points toward the ears. The hinge
stays with the front; a temple pair slides toward +Z along its own root axis.
The 0.20 mm slide clearance is a CAD starting value, not a tooling tolerance.
"""

from dataclasses import dataclass

from build123d import Box, Color, Cylinder, Pos, Rot, fillet

CONNECTOR_X = 69.0
HINGE_Y = 6.0
SOCKET_STOP_Z = -10.0
RAIL_REAR_Z = -17.0
INSERT_CLEARANCE = 0.20
LATCH_TRAVEL = 1.65

METAL = Color(0.64, 0.67, 0.68)
SPRING = Color(0.26, 0.28, 0.28)


@dataclass(frozen=True)
class ConnectorSpec:
    x: float
    y: float
    z: float
    rail_rear_z: float
    insertion_direction: tuple[int, int, int] = (0, 0, 1)


def connector_spec(side: int) -> ConnectorSpec:
    if side not in (-1, 1):
        raise ValueError("side must be -1 or 1")
    return ConnectorSpec(side * CONNECTOR_X, HINGE_Y, SOCKET_STOP_Z, RAIL_REAR_Z)


def _part(shape, name: str, color: Color):
    shape.label = name
    shape.color = color
    return shape


def front_connector(side: int, housing_color: Color):
    """Hinge, flat tongue, and spring bump all remain with the front."""
    x = side * CONNECTOR_X
    housing = Pos(x, HINGE_Y, -7.5) * fillet(Box(6.0, 8.2, 5.0).edges(), radius=.85)
    pin = Pos(x, HINGE_Y, -7.5) * Rot(90, 0, 0) * Cylinder(0.8, 10.4)
    tongue = Pos(x, HINGE_Y + .6, -13.5) * fillet(Box(3.8, 5.2, 7.0).edges(), radius=.18)
    # The blade is fixed at its forward end and can deflect into this pocket.
    blade_pocket = Pos(x, HINGE_Y + 2.15, -14.3) * Box(2.25, 2.1, 4.6)
    tongue = tongue - blade_pocket
    blade = Pos(x, HINGE_Y + 2.9, -14.2) * Box(2.0, .35, 4.8)
    # Ten hundredths of overlap joins the catch to the spring blade; without
    # it the exported parts appear to touch but cannot transmit release force.
    bump = Pos(x, HINGE_Y + 3.95, -14.1) * fillet(
        Box(2.0, 1.9, 2.4).edges(), radius=.18,
    )
    word = "left" if side < 0 else "right"
    return [
        _part(housing, f"{word}_hinge_housing", housing_color),
        _part(pin, f"{word}_hinge_pin", METAL),
        _part(tongue, f"{word}_flat_tongue", METAL),
        _part(blade, f"{word}_spring_blade", SPRING),
        _part(bump, f"{word}_spring_bump", METAL),
    ]


def temple_socket(side: int, shell_color: Color):
    """Shared rectangular blind socket and recessed top locking hole."""
    x = side * CONNECTOR_X
    body = Pos(x, HINGE_Y, -15.5) * fillet(Box(7.4, 10.6, 11.0).edges(), radius=.9)
    cavity = Pos(x, HINGE_Y + .6, -13.65) * Box(
        3.8 + 2*INSERT_CLEARANCE, 5.2 + 2*INSERT_CLEARANCE, 7.7,
    )
    lock_hole = Pos(x, HINGE_Y + 4.35, -14.1) * Box(2.8, 2.1, 3.2)
    body = body - cavity - lock_hole
    word = "left" if side < 0 else "right"
    return [_part(body, f"{word}_female_socket", shell_color)]
