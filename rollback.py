"""Inverse-operation log; one entry per successful state change."""
from phase2_baseline import RideLink as Baseline

class RideLink(Baseline):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.history = []

    def add_driver(self, driver_id, x, y, free=True):
        super().add_driver(driver_id, x, y, free)
        self.history.append(('add', driver_id))

    def update_location(self, driver_id, x, y):
        d = self.drivers[driver_id]
        old = (d.x, d.y)
        super().update_location(driver_id, x, y)
        if old != (x, y):
            self.history.append(('move', driver_id, *old))

    def set_availability(self, driver_id, free):
        old = self.drivers[driver_id].free
        super().set_availability(driver_id, free)
        if old != free:
            self.history.append(('free', driver_id, old))

    def undo(self, k):
        """Expected O(k) time, O(1) auxiliary space; reject invalid requests atomically."""
        if type(k) is not int or not 1 <= k <= 100 or k > len(self.history):
            raise ValueError('k must be 1..100 and within available history')
        for _ in range(k):
            op, driver_id, *old = self.history.pop()
            if op == 'add':
                d = self.drivers[driver_id]
                if d.free: self._remove(driver_id, d.cell)
                del self.drivers[driver_id]
            elif op == 'move':
                Baseline.update_location(self, driver_id, *old)
            else:
                Baseline.set_availability(self, driver_id, *old)
