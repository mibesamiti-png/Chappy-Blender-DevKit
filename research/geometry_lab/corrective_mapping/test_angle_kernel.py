import math,unittest
from angle_kernel import signed_twist_deg,coefficients
class KernelTests(unittest.TestCase):
    def test_signed_and_hemisphere(self):
        for a in range(-175,176,5):
            q=(math.cos(math.radians(a)/2),math.sin(math.radians(a)/2),0,0)
            self.assertAlmostEqual(signed_twist_deg(q,(1,0,0)),a,places=8)
            self.assertAlmostEqual(signed_twist_deg(tuple(-x for x in q),(1,0,0)),a,places=8)
    def test_swing_twist(self):
        for a in range(-130,131,10):
            for b in range(-80,81,10):
                x=math.radians(a)/2;y=math.radians(b)/2
                q=(math.cos(y)*math.cos(x),math.cos(y)*math.sin(x),math.sin(y)*math.cos(x),-math.sin(y)*math.sin(x))
                self.assertAlmostEqual(signed_twist_deg(q,(1,0,0)),a,places=8)
    def test_interpolation(self):
        for knots in ([45,75,105],[45,90,120]):
            last=None
            for j in range(-200,1501):
                a=j/10;w=coefficients(a,knots)
                self.assertTrue(all(0<=v<=1 for v in w));self.assertLessEqual(sum(v>0 for v in w),2)
                self.assertAlmostEqual(sum(w),min(1,max(0,a/knots[0])))
                if last is not None:self.assertLessEqual(max(abs(x-y) for x,y in zip(w,last)),.1/min(b-a for a,b in zip([0]+knots,knots))+1e-9)
                last=w
    def test_invalid(self):
        for q,axis in [((0,0,1,0),(1,0,0)),((0,0,0,0),(1,0,0)),((1,0,0,0),(0,0,0)),((float('nan'),0,0,0),(1,0,0))]:
            with self.assertRaises(ValueError):signed_twist_deg(q,axis)
        for angle,knots in [(float('inf'),[45,75,105]),(30,[45,45]),(30,[float('nan')]),(30,[])]:
            with self.assertRaises(ValueError):coefficients(angle,knots)
if __name__=='__main__':unittest.main()
