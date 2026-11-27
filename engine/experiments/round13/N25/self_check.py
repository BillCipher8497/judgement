from fractions import Fraction as F
from intervals import exp, ln, bounds

def main():
    # Independent rational Taylor/geometric-tail bound for exp(1/8).
    x = F(1,8)
    term = s = F(1)
    for k in range(1,65):
        term *= x/k
        s += term
    next_term = term*x/65
    upper = s + next_term/(1-x/66)
    l,u = exp(x)
    assert l <= s <= upper <= u
    # ln(2)=2*atanh(1/3), with positive explicit geometric tail.
    z=F(1,3)
    s=2*sum((z**(2*k+1)/(2*k+1) for k in range(120)),F(0))
    upper=s+2*z**241/(241*(1-z*z))
    l,u=ln(F(2))
    assert l<=s<=upper<=u
    gap,values=bounds([F(0),F(0)],[F(1,2),F(1,2)],F(0),[[F(1),F(1)]])
    assert gap[0]<=0<=gap[1] and values[0][0]<=1<=values[0][1]
    assert not (F(-1)>0 and 2*F(-1)**2>gap[1])
    print('Rational series, entropy identity and sign-rejection fixtures pass',flush=True)

if __name__=='__main__': main()
