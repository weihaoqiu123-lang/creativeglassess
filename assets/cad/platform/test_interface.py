"""Checks for the shared M connector, in millimetres."""

import unittest

from interface import (
    CONNECTOR_X,
    HINGE_Y,
    INSERT_CLEARANCE,
    LATCH_TRAVEL,
    RAIL_REAR_Z,
    SOCKET_STOP_Z,
    connector_spec,
    front_connector,
    temple_socket,
)
from build123d import Color, Pos


class InterfaceTests(unittest.TestCase):
    def test_mirror_datums_and_insertion(self):
        left = connector_spec(-1)
        right = connector_spec(1)
        self.assertEqual(left.x, -right.x)
        self.assertEqual(left.y, right.y)
        self.assertEqual(left.z, right.z)
        self.assertEqual(abs(left.x), CONNECTOR_X)
        self.assertEqual(left.y, HINGE_Y)
        self.assertEqual(left.z, SOCKET_STOP_Z)
        self.assertLess(RAIL_REAR_Z, SOCKET_STOP_Z)
        self.assertGreaterEqual(INSERT_CLEARANCE, 0.15)
        self.assertLessEqual(INSERT_CLEARANCE, 0.25)

    def test_flat_tongue_matches_front_opening_socket(self):
        for side in (-1, 1):
            front = front_connector(side, Color(.5,.5,.5))
            temple = temple_socket(side, Color(.5,.5,.5))
            by_name = {part.label: part for part in front + temple}
            word = "left" if side < 0 else "right"
            tongue = by_name[f"{word}_flat_tongue"]
            socket = by_name[f"{word}_female_socket"]
            bump = by_name[f"{word}_spring_bump"]
            self.assertLess((tongue & socket).volume, 1e-6)
            self.assertLess((bump & socket).volume, 1e-6)
            self.assertLess((by_name[f"{word}_hinge_housing"] & socket).volume, 1e-6)
            self.assertLess(tongue.bounding_box().max.Z, SOCKET_STOP_Z + .01)
            self.assertLess(bump.bounding_box().max.Y, socket.bounding_box().max.Y)
            self.assertGreater(bump.bounding_box().max.Y, socket.bounding_box().min.Y)

    def test_release_button_has_clear_travel(self):
        for side in (-1, 1):
            front = front_connector(side, Color(.5,.5,.5))
            socket = temple_socket(side, Color(.5,.5,.5))[0]
            bump = next(part for part in front if "spring_bump" in part.label)
            tongue = next(part for part in front if "flat_tongue" in part.label)
            pressed = Pos(0, -LATCH_TRAVEL, 0) * bump
            self.assertLess((pressed & socket).volume, 1e-6)
            self.assertLess((pressed & tongue).volume, 1e-6)
            self.assertLess(pressed.bounding_box().max.Y, HINGE_Y + 3.4)
            # The raised bump stops a pull. Once depressed, the same socket
            # can pass both it and the tongue all the way off the frame.
            self.assertGreater((bump & (Pos(0, 0, -1) * socket)).volume, 1e-3)
            for distance in (1, 2, 4, 6, 8):
                withdrawn = Pos(0, 0, -distance) * socket
                self.assertLess((pressed & withdrawn).volume, 1e-6)
                self.assertLess((tongue & withdrawn).volume, 1e-6)


if __name__ == "__main__":
    unittest.main()
