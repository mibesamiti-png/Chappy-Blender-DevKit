# Integer separating-axis test on exact binary coordinates; closed triangles.
from itertools import combinations

def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def integer_points(points):
 q=[[float(x).as_integer_ratio() for x in p] for p in points];d=max(y for p in q for x,y in p);return [tuple(x*(d//y) for x,y in p) for p in q]
def intersects(a,b):
 ea=[sub(a[(i+1)%3],a[i]) for i in range(3)];eb=[sub(b[(i+1)%3],b[i]) for i in range(3)];na=cross(ea[0],ea[1]);nb=cross(eb[0],eb[1]);
 if not any(na) or not any(nb):return None
 axes=[na,nb]+[cross(x,y) for x in ea for y in eb]
 # Coplanar SAT needs in-plane edge normals; valid separating axes in general as well.
 axes += [cross(na,x) for x in ea]+[cross(nb,x) for x in eb]
 for ax in axes:
  if not any(ax):continue
  ap=[dot(ax,p) for p in a];bp=[dot(ax,p) for p in b]
  if max(ap)<min(bp) or max(bp)<min(ap):return False
 return True

def tests():
 a=[(0,0,0),(4,0,0),(0,4,0)]
 cases=[([(1,1,-1),(1,1,1),(3,1,0)],True), ([(3,3,-1),(3,3,1),(4,4,0)],False), ([(1,1,0),(2,1,0),(1,2,0)],True), ([(3,3,0),(4,3,0),(3,4,0)],False), ([(4,0,0),(5,0,0),(4,1,0)],True), ([(0,0,1),(4,0,1),(0,4,1)],False), ([(0,0,0),(1,1,1),(2,2,2)],None)]
 for b,want in cases:assert intersects(a,b)==want and intersects(b,a)==want,(b,want)
 return len(cases)
if __name__=='__main__': print('synthetic',tests())
