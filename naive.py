"""Full-scan comparator preserving the inherited ring cutoff and tie rules."""
from optimized import RideLink as Optimized
class RideLink(Optimized):
    def match(self,x,y):
        cx,cy=self._cell(x,y)
        rings={}
        for i,d in self.drivers.items():
            if not d.free: continue
            distance=(d.x-x)**2+(d.y-y)**2
            if distance <= self.RADIUS**2:
                r=max(abs(d.cell[0]-cx),abs(d.cell[1]-cy))
                count,best=rings.get(r,(0,None)); key=(distance,i)
                rings[r]=(count+1,key if best is None or key<best else best)
        count=0; best=None
        for r in sorted(rings):
            c,key=rings[r]; count+=c
            if best is None or key<best: best=key
            if count>=3: break
        return None if best is None else best[1]
