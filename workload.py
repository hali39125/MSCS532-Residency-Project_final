"""Deterministic benchmark inputs; coordinates are meters."""
import random

def generate(n, seed=532):
    rng = random.Random(seed)
    drivers = [(str(i), rng.random()*10000, rng.random()*10000) for i in range(n)]
    forward = []
    for i in range(5000):
        forward.append(('update_location', (str(rng.randrange(n)), rng.random()*10000, rng.random()*10000)))
        if (i+1)%10 == 0:
            forward.append(('match', (rng.random()*10000, rng.random()*10000)))
    undos = [rng.randint(1,100) for _ in range(50)]
    return drivers, forward, undos

def populate(cls, drivers):
    engine = cls()
    for args in drivers: engine.add_driver(*args)
    return engine

def replay(engine, forward):
    for op, args in forward: getattr(engine, op)(*args)
