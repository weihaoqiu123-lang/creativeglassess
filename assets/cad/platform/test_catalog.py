"""Catalog invariants shared by CAD, web viewer and product stills."""

import unittest

from catalog import FRONTS, TEMPLES, front_parts, temple_parts


class CatalogTests(unittest.TestCase):
    def test_six_by_six_and_unique_ids(self):
        self.assertEqual(len(FRONTS), 6)
        self.assertEqual(len(TEMPLES), 6)
        self.assertEqual(len(set(FRONTS)), 6)
        self.assertEqual(len(set(TEMPLES)), 6)

    def test_every_front_carries_its_own_lenses_and_connectors(self):
        for style in FRONTS:
            with self.subTest(style=style):
                parts = front_parts(style)
                names = [item.label for item in parts]
                self.assertEqual(sum("lens_blank" in n for n in names), 2)
                self.assertEqual(sum("flat_tongue" in n for n in names), 2)
                self.assertEqual(sum("spring_bump" in n for n in names), 2)
                self.assertTrue(all(item.is_valid for item in parts))

    def test_every_temple_pair_carries_matching_sockets(self):
        for style in TEMPLES:
            with self.subTest(style=style):
                parts = temple_parts(style)
                names = [item.label for item in parts]
                self.assertEqual(sum("female_socket" in n for n in names), 2)
                self.assertTrue(all(item.is_valid for item in parts))

    def test_temple_bodies_are_six_distinct_sculptures(self):
        volumes = []
        for style in TEMPLES:
            body = next(part for part in temple_parts(style)
                        if part.label == "right_temple_body")
            volumes.append(round(body.volume, 1))
        self.assertEqual(len(set(volumes)), 6,
                         "Temple options need distinct solid shapes, not color changes")


if __name__ == "__main__":
    unittest.main()
