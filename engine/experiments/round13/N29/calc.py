from fractions import Fraction as F
from decimal import Decimal as D,localcontext,ROUND_FLOOR,ROUND_CEILING
def enc(x,op,precision=80):
    x=F(x)
    with localcontext() as c:
        c.prec=precision;c.rounding=ROUND_FLOOR;lo=D(x.numerator)/D(x.denominator);c.rounding=ROUND_CEILING;hi=D(x.numerator)/D(x.denominator)
        return F(getattr(lo,op)().next_minus()),F(getattr(hi,op)().next_plus())
def ratio(nl,nu,zl,zu):
    a=[x/z for x in (nl,nu) for z in (zl,zu)];return min(a),max(a)
def product(theta,owners,Q,post,chosen,bad):
    energy=[sum((theta[3*j+k] for j,k in enumerate(row)),F(0)) for row in owners];shift=max(energy);ex=[enc(e-shift,'exp') for e in energy];zl=sum(x[0] for x in ex);zu=sum(x[1] for x in ex);contrasts=[]
    for other in bad:
        d=[row[chosen]-row[other] for row in Q];nl=sum((v*x[0 if v>=0 else 1] for v,x in zip(d,ex)),F(0));nu=sum((v*x[1 if v>=0 else 0] for v,x in zip(d,ex)),F(0));lo,hi=ratio(nl,nu,zl,zu);contrasts.append({'other':other,'lower':str(lo),'upper':str(hi)})
    lower_error=upper_error=F(0)
    for j in range(len(owners[0])):
        for k in range(3):
            nl=sum((x[0] for row,x in zip(owners,ex) if row[j]==k),F(0));nu=sum((x[1] for row,x in zip(owners,ex) if row[j]==k),F(0));lo,hi=ratio(nl,nu,zl,zu);b=F(sum(owners[i][j]==k for i in post),len(post));lower=F(0) if lo<=b<=hi else min(abs(lo-b),abs(hi-b));upper=max(abs(lo-b),abs(hi-b));lower_error=max(lower_error,lower);upper_error=max(upper_error,upper)
    target=sum((energy[i] for i in post),F(0))/len(post);lr=enc(F(len(post)),'ln');kl=(shift+enc(zl,'ln')[0]-target-lr[1],shift+enc(zu,'ln')[1]-target-lr[0])
    return {'contrasts':contrasts,'correct_set_certified':all(F(x['lower'])>0 for x in contrasts),'marginal_error_lower':str(lower_error),'marginal_error_upper':str(upper_error),'KL_lower':str(kl[0]),'KL_upper':str(kl[1])}
def joint(q,Q,post):
    values=[sum((p*row[a] for p,row in zip(q,Q)),F(0)) for a in range(len(Q[0]))]
    if any(q[i]==0 for i in post):kl=None
    else:
        lr=enc(F(len(post)),'ln');logs=[enc(q[i],'ln') for i in post];kl=[str(-lr[1]-sum(x[1] for x in logs)/len(post)),str(-lr[0]-sum(x[0] for x in logs)/len(post))]
    return list(map(str,values)),kl
