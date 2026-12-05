from naive import RideLink
from optimized import RideLink as Optimized
from benchmark import timing
from workload import generate,populate
if __name__=='__main__':
    for n in (10000,50000):
        d,w,u=generate(n)
        a,b=populate(RideLink,d),populate(Optimized,d)
        for op,args in w:
            assert getattr(a,op)(*args)==getattr(b,op)(*args)
        for k in u: a.undo(k); b.undo(k)
        assert a.drivers==b.drivers and a.grid==b.grid
        print(f'N={n}: naive scan full workload {timing(RideLink,d,w,u)*1000:.3f} ms; all matches and final state agree')
