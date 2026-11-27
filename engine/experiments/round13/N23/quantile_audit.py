"""Independent closed-form df7 CDF resolves inverse-library discrepancy.

Uses no scipy statistics or primary CI routine; deterministic Decimal100
arithmetic with Machin pi, atan Taylor tails and fixed bisection. This audit
is a numerical cross-check, not a sampling experiment or new scientific draw.
"""
from decimal import Decimal as D,localcontext
from pathlib import Path
import json
T=Path(__file__).resolve().parent

def main():
    with localcontext() as c:
        c.prec=100
        def atan_small(x):
            assert abs(x)<=D('.2')
            return sum(((-1)**k*x**(2*k+1)/D(2*k+1) for k in range(80)),D(0))
        pi=16*atan_small(D(1)/5)-4*atan_small(D(1)/239)
        root7=D(7).sqrt()
        def cdf(x):
            u=x/root7
            theta=atan_small(u) if abs(u)<=D('.2') else pi/4+atan_small((u-1)/(u+1))
            den=1+u*u;s2=2*u/den;s4=4*u*(1-u*u)/(den*den);s6=6*u/den-32*u**3/(den**3)
            return D('.5')+(theta+D(3)/4*s2+D(3)/20*s4+s6/60)/pi
        assert cdf(D(0))==D('.5')
        lo=D('2.36');hi=D('2.37');target=D('.975')
        for _ in range(120):
            mid=(lo+hi)/2
            if cdf(mid)<target:lo=mid
            else:hi=mid
        original=D('2.3646242510102993');scipy=D('2.364624251592784')
        result={'df':7,'probability':'.975','critical_bracket_decimal':[str(lo),str(hi)],'original_constant':str(original),'scipy_comparator_constant':str(scipy),'cdf_original_minus_target':str(cdf(original)-target),'cdf_scipy_minus_target':str(cdf(scipy)-target),'original_absolute_quantile_error_upper':str(max(abs(original-lo),abs(original-hi))),'scipy_absolute_quantile_error_lower':str(min(abs(scipy-lo),abs(scipy-hi))),'nearest_binary_float':float((lo+hi)/2),'method':'Closed-form integral of cos^6: CDF=.5+(theta+3sin2theta/4+3sin4theta/20+sin6theta/60)/pi. Machin pi and80term alternating atan series, Decimal100,120 bisections. Tail/roundoff vastly below separation; not a formally interval-certified special-function implementation.','scope':'Independent quantile diagnostic; do not assume scipy inverse more accurate than original. Proof interpretation pending external audit.'}
        (T/'results/quantile_audit.json').write_text(json.dumps(result,indent=2)+'\n')
        print(result,flush=True)
if __name__=='__main__':main()
