"""Fused location update and reduced per-candidate arithmetic."""
from math import ceil
from rollback import RideLink as Rollback

class RideLink(Rollback):
    def update_location(self, driver_id, x, y):
        """Expected amortized O(1) time and added history space."""
        d = self.drivers[driver_id]
        cell = self._cell(x, y)
        if d.x == x and d.y == y:
            return
        self.history.append(('move', driver_id, d.x, d.y))
        if d.free and cell != d.cell:
            self._remove(driver_id, d.cell)
            self._insert(driver_id, cell)
        d.x, d.y, d.cell = x, y, cell

    def match(self, rider_x, rider_y):
        """Expected O(B+C), O(1) auxiliary space; same ring and tie semantics."""
        cx, cy = self._cell(rider_x, rider_y)
        grid, drivers = self.grid, self.drivers
        radius2 = self.RADIUS * self.RADIUS
        best_id, best_distance, count = None, float('inf'), 0
        for r in range(ceil(self.RADIUS / self.CELL)+1):
            for cell in self._ring(cx, cy, r):
                for driver_id in grid.get(cell, ()):
                    d = drivers[driver_id]
                    dx, dy = d.x-rider_x, d.y-rider_y
                    distance = dx**2 + dy**2
                    if d.free and distance <= radius2:
                        count += 1
                        if distance < best_distance or (distance == best_distance and (best_id is None or driver_id < best_id)):
                            best_id, best_distance = driver_id, distance
            if count >= 3: break
        return best_id
