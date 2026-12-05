import unittest
from optimized import RideLink

class TestRideLink(unittest.TestCase):
    def setUp(self):
        self.e = RideLink()

    def invariant(self):
        actual = [(i, cell) for cell, ids in self.e.grid.items() for i in ids]
        expected = [(i, d.cell) for i, d in self.e.drivers.items() if d.free]
        self.assertCountEqual(actual, expected)
        for d in self.e.drivers.values():
            self.assertEqual(d.cell, self.e._cell(d.x, d.y))

    def test_move(self):
        self.e.add_driver('a', 10, 10)
        self.e.update_location('a', 20, 20)
        self.invariant()
        self.e.update_location('a', 260, 20)
        self.assertNotIn((0,0), self.e.grid)
        self.invariant()

    def test_availability(self):
        self.e.add_driver('a', 10, 10, False)
        self.e.update_location('a', 300, 10)
        self.invariant()
        self.e.set_availability('a', True)
        self.e.set_availability('a', True)
        self.invariant()
        self.e.set_availability('a', False)
        self.e.set_availability('a', False)
        self.invariant()

    def test_nearest_and_busy(self):
        self.e.add_driver('a', 100, 100)
        self.e.add_driver('b', 200, 100)
        self.e.add_driver('busy', 101, 100, False)
        self.assertEqual(self.e.match(102,100), 'a')
        self.e.set_availability('a', False)
        self.assertEqual(self.e.match(102,100), 'b')

    def test_empty(self):
        self.assertIsNone(self.e.match(0,0))

    def test_radius_boundary(self):
        self.e.add_driver('edge', 2000, 0)
        self.e.add_driver('outside', 2000.1, 0)
        self.assertEqual(self.e.match(0,0), 'edge')
        self.e.set_availability('edge', False)
        self.assertIsNone(self.e.match(0,0))

    def test_ring_early_stop(self):
        for i, x in enumerate((100,110,120)):
            self.e.add_driver(str(i), x, 100)
        self.e.add_driver('closer', 250, 100)
        # Rider at 249: adjacent cell has a closer driver, but ring 0 has 3.
        self.assertEqual(self.e.match(249,100), '2')

    def test_tie(self):
        self.e.add_driver('b', 110, 100)
        self.e.add_driver('a', 90, 100)
        self.assertEqual(self.e.match(100,100), 'a')

    def test_invalid(self):
        self.e.add_driver('a', 10, 10)
        with self.assertRaises(ValueError): self.e.add_driver('a', 0, 0)
        for x in (-1, 10000, float('nan')):
            with self.assertRaises(ValueError): self.e.update_location('a', x, 0)
        with self.assertRaises(ValueError): self.e.match(-1,0)
        self.invariant()
        self.assertEqual(self.e.drivers['a'].x, 10)

    def test_unknown(self):
        with self.assertRaises(KeyError): self.e.update_location('x', 0, 0)
        with self.assertRaises(KeyError): self.e.set_availability('x', True)
        with self.assertRaises(KeyError): self.e.eta('x', 0, 0)

    def test_stats(self):
        self.e.add_driver('a', 0, 0)
        self.e.add_driver('b', 10, 10, False)
        self.assertEqual(self.e.stats(), {'total':2,'available':1,'unavailable':1,'drivers_per_cell':{(0,0):2}})
        self.assertEqual(self.e.eta('a', 3, 4), 5)

if __name__ == '__main__': unittest.main()
