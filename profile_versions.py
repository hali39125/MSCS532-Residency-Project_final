import cProfile,pstats
from benchmark import VERSIONS, full
from workload import generate,populate
for n in (10000,50000):
    d,w,u=generate(n)
    for name,cls in VERSIONS:
        e=populate(cls,d); p=cProfile.Profile(); p.runcall(full,e,w,u)
        print('\n',n,name); pstats.Stats(p).strip_dirs().sort_stats('cumulative').print_stats(16)
