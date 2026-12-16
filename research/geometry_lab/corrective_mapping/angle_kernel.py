"""Generic pure-Python angle and piecewise corrective coefficient kernel.
Quaternion in (w,x,y,z); axis is unit in rest-bone-local frame.
Swing-twist is a convention, not a general anatomical Euler decomposition.
"""
import math

def signed_twist_deg(q, axis):
    if len(q)!=4 or len(axis)!=3 or not all(math.isfinite(x) for x in (*q,*axis)): raise ValueError('invalid quaternion/axis')
    n=math.sqrt(sum(x*x for x in q)); an=math.sqrt(sum(x*x for x in axis))
    if n<1e-12 or an<1e-12: raise ValueError('invalid quaternion/axis')
    w=q[0]/n; p=sum(q[i+1]*axis[i]/an/n for i in range(3))
    if math.hypot(w,p)<1e-6: raise ValueError('undefined twist at 180 degree swing')
    a=math.degrees(2*math.atan2(p,w))
    return (a+180)%360-180

def coefficients(angle, knots):
    if not math.isfinite(angle) or not knots or not all(math.isfinite(x) for x in knots) or knots[0]<=0 or any(a>=b for a,b in zip(knots,knots[1:])): raise ValueError('invalid angle/knots')
    a=max(0.,min(float(knots[-1]),angle)); weights=[0.]*len(knots)
    for i,(lo,hi) in enumerate(zip([0]+list(knots[:-1]),knots)):
        if lo<=a<=hi:
            t=(a-lo)/(hi-lo); weights[i]=t
            if i: weights[i-1]=1-t
            break
    return weights
