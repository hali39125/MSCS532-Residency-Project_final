"""Run from phase3: python3 benchmark.py. All timing excludes setup and generation."""
import cProfile, pstats, timeit, tracemalloc, statistics, gc, platform
from phase2_baseline import RideLink as Baseline
from rollback import RideLink as Rollback
from optimized import RideLink as Optimized
from workload import generate, populate, replay

VERSIONS = [('phase2', Baseline), ('rollback', Rollback), ('optimized', Optimized)]

def full(e, w, u):
    replay(e,w)
    if hasattr(e,'undo'):
        for k in u: e.undo(k)

def timing(cls,d,w,u, repeats=3):
    samples=[]
    for _ in range(repeats):
        e=populate(cls,d)
        samples.append(timeit.Timer(lambda: full(e,w,u)).timeit(number=1))
        del e
    return statistics.median(samples)

def memory(cls,d,w):
    e=populate(cls,d)
    if hasattr(e,'history'): e.history.clear() # isolate incremental update memory only
    gc.collect(); tracemalloc.start()
    replay(e,w)
    current,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    return current,peak

def main():
    print(platform.python_version(), platform.platform())
    for n in (10000,50000):
        d,w,u=generate(n); updates=[item for item in w if item[0]=='update_location']
        print(f'\nN={n}; 5000 updates, 500 matches, 50 undo requests; sum(k)={sum(u)}')
        print('version       forward ms    undo ms*    full ms     update us/call   retained B   peak B')
        for name,cls in VERSIONS:
            forward=timing(cls,d,w,[]); total=timing(cls,d,w,u)
            undo_samples=[]
            if cls is not Baseline:
                for _ in range(3):
                    e=populate(cls,d); replay(e,w)
                    undo_samples.append(timeit.Timer(lambda: [e.undo(k) for k in u]).timeit(number=1))
            undo_text=f'{statistics.median(undo_samples)*1000:9.3f}' if undo_samples else '      N/A'
            update=timing(cls,d,updates,[])/5000*1e6
            current,peak=memory(cls,d,updates)
            print(f'{name:12} {forward*1000:10.3f} {undo_text} {total*1000:10.3f} {update:15.3f} {current:12} {peak:9}')
        print('* undo separately timed; full includes forward + undo only where supported. Phase2 full is forward-only.')
        print('Memory: net traced allocations and peak during 5000 updates, setup excluded; not RSS.')

if __name__=='__main__': main()
