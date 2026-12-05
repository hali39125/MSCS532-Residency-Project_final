import unittest, random
from optimized import RideLink
from rollback import RideLink as Reference
from phase2_baseline import RideLink as Baseline
from workload import generate, populate

def state(e):
    return ({i:(d.x,d.y,d.free,d.cell) for i,d in e.drivers.items()}, {c:set(ids) for c,ids in e.grid.items()})

class UndoTests(unittest.TestCase):
    def invariant(self,e):
        self.assertEqual({(i,c) for c,ids in e.grid.items() for i in ids}, {(i,d.cell) for i,d in e.drivers.items() if d.free})
        for d in e.drivers.values(): self.assertEqual(d.cell,e._cell(d.x,d.y))
        self.assertTrue(all(e.grid.values()))
    def test_mixed(self):
        for cls in (Reference,RideLink):
            e=cls(); e.add_driver('a',10,10); initial=state(e)
            e.update_location('a',300,20); e.set_availability('a',False); e.update_location('a',600,20); e.add_driver('b',1,2,False)
            e.match(0,0); e.stats(); e.undo(4); self.assertEqual(state(e),initial); self.invariant(e)
            e.undo(1); self.assertEqual(state(e),({},{}))
    def test_noops_invalid(self):
        e=RideLink(); e.add_driver('a',10,10); s=state(e)
        e.update_location('a',10,10); e.set_availability('a',True)
        with self.assertRaises(ValueError): e.update_location('a',-1,0)
        with self.assertRaises(ValueError): e.add_driver('a',0,0)
        for k in (0,101,2,True,1.5):
            with self.assertRaises(ValueError): e.undo(k)
            self.assertEqual(state(e),s)
        e.undo(1); self.assertFalse(e.drivers)
    def test_consecutive_100(self):
        e=RideLink(); e.add_driver('a',0,0); s=state(e)
        for i in range(1,201): e.update_location('a',i*3,0)
        e.undo(100); self.assertEqual(e.drivers['a'].x,300); self.invariant(e)
        e.undo(100); self.assertEqual(state(e),s); self.invariant(e)
        e.update_location('a',800,0); e.undo(1); self.assertEqual(state(e),s)
    def test_random_history(self):
        rng=random.Random(532); e=RideLink(); snapshots=[state(e)]
        for i in range(12): e.add_driver(str(i),i*250,0); snapshots.append(state(e))
        for _ in range(200):
            i=str(rng.randrange(12)); old=state(e)
            if rng.random()<.5: e.update_location(i,rng.randrange(10000),rng.randrange(10000))
            else: e.set_availability(i,not e.drivers[i].free)
            if state(e)!=old: snapshots.append(state(e))
        for k in (100,50,25,1):
            e.undo(k); del snapshots[-k:]; self.assertEqual(state(e),snapshots[-1]); self.invariant(e)
    def test_match_equivalence(self):
        d,w,u=generate(10000); a=populate(Baseline,d); b=populate(RideLink,d)
        for op,args in w:
            self.assertEqual(getattr(a,op)(*args),getattr(b,op)(*args))
        self.assertEqual(state(a),state(b)); self.invariant(b)

if __name__=='__main__': unittest.main()
