"""Single-threaded, in-memory RideLink dispatch proof of concept."""
from dataclasses import dataclass
from math import floor, isfinite, hypot, ceil

@dataclass
class Driver:
    x: float
    y: float
    free: bool
    cell: tuple[int, int]

class RideLink:
    CELL = 250
    RADIUS = 2000
    def __init__(self, width=10000, height=10000):
        if not all(isfinite(v) and v > 0 for v in (width, height)):
            raise ValueError('City dimensions must be positive and finite')
        self.width, self.height = width, height
        self.drivers = {}
        self.grid = {}

    def _cell(self, x, y):
        if not (isfinite(x) and isfinite(y) and 0 <= x < self.width and 0 <= y < self.height):
            raise ValueError('Position outside city')
        return floor(x / self.CELL), floor(y / self.CELL)

    def _insert(self, driver_id, cell):
        self.grid.setdefault(cell, set()).add(driver_id)

    def _remove(self, driver_id, cell):
        bucket = self.grid[cell]
        bucket.remove(driver_id)
        if not bucket:
            del self.grid[cell]

    def add_driver(self, driver_id, x, y, free=True):
        """Register unique string ID; expected O(1) time and added space."""
        if driver_id in self.drivers:
            raise ValueError('Duplicate driver ID')
        if not isinstance(driver_id, str) or not isinstance(free, bool):
            raise ValueError('Expected string ID and boolean availability')
        cell = self._cell(x, y)
        self.drivers[driver_id] = Driver(x, y, free, cell)
        if free:
            self._insert(driver_id, cell)

    def update_location(self, driver_id, x, y):
        """Expected O(1) time and auxiliary space; validate before mutation."""
        driver = self.drivers[driver_id]
        new_cell = self._cell(x, y)
        if driver.free and new_cell != driver.cell:
            self._remove(driver_id, driver.cell)
            self._insert(driver_id, new_cell)
        driver.x, driver.y, driver.cell = x, y, new_cell

    def set_availability(self, driver_id, free):
        """Expected O(1) time and auxiliary space; repeated calls are safe."""
        driver = self.drivers[driver_id]
        if not isinstance(free, bool):
            raise ValueError('Availability must be boolean')
        if free == driver.free:
            return
        if free:
            self._insert(driver_id, driver.cell)
        else:
            self._remove(driver_id, driver.cell)
        driver.free = free

    @staticmethod
    def _ring(cx, cy, r):
        if r == 0:
            yield cx, cy
            return
        for x in range(cx-r, cx+r+1):
            yield x, cy-r
            yield x, cy+r
        for y in range(cy-r+1, cy+r):
            yield cx-r, y
            yield cx+r, y

    def match(self, rider_x, rider_y):
        """Return nearest eligible scanned ID or None; expected O(B+C) time,
        O(1) auxiliary space; B visited cells, C examined IDs. Worst O(n)
        in driver count for fixed grid radius, assuming ordinary hashing.
        """
        cx, cy = self._cell(rider_x, rider_y)
        count = 0
        best = None
        for r in range(ceil(self.RADIUS / self.CELL)+1):
            for cell in self._ring(cx, cy, r):
                for driver_id in self.grid.get(cell, ()):
                    driver = self.drivers[driver_id]
                    distance2 = (driver.x-rider_x)**2 + (driver.y-rider_y)**2
                    if driver.free and distance2 <= self.RADIUS**2:
                        count += 1
                        key = (distance2, driver_id)
                        if best is None or key < best:
                            best = key
            if count >= 3:
                break
        return None if best is None else best[1]

    def stats(self):
        """O(n) expected time; O(g) output space for occupied cells."""
        counts = {}
        available = 0
        for driver in self.drivers.values():
            counts[driver.cell] = counts.get(driver.cell, 0) + 1
            available += driver.free
        return {'total': len(self.drivers), 'available': available,
                'unavailable': len(self.drivers)-available, 'drivers_per_cell': counts}

    def eta(self, driver_id, rider_x, rider_y):
        """O(1) distance-only placeholder in meters; not travel time."""
        driver = self.drivers[driver_id]
        self._cell(rider_x, rider_y)
        return hypot(driver.x-rider_x, driver.y-rider_y)
