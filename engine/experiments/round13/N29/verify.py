"""Independent65digit normalized probabilities and exact mixture algebra."""
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal as D,localcontext,ROUND_FLOOR,ROUND_CEILING
import json,hashlib,time,os
T=Path(__file__).resolve().parent;R=T.parent
def enc(x,kind):
    with localcontext() as c:
        c.prec=65;c.rounding=ROUND_FLOOR;lo=D(x.numerator)/D(x.denominator);c.rounding=ROUND_CEILING;hi=D(x.numerator)/D(x.denominator)
        return F(getattr(lo,kind)().next_minus()),F(getattr(hi,kind)().next_plus())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    frozen=json.loads((T/'results/sources.json').read_text());assert all(sha(Path(p))==h for p,h in frozen.items());manifest=json.loads((R/'N27/results/witness_export.json').read_text());nu=nj=expected_nu=0;checked=[]
    for item in manifest['packets']:
        assert time.time()<float(os.environ['JUDGEMENT_JOB_DEADLINE']);w=json.loads((R/'N27/results/witnesses'/item['file']).read_text());s=json.loads((T/'results'/item['file']).read_text());o=w['table']['owners'];Q=w['table']['Q'];post=w['table']['posterior'];true=[F(sum(Q[i][a] for i in post),len(post)) for a in range(len(Q[0]))];good=[a for a,v in enumerate(true) if v==max(true)];bad=[a for a,v in enumerate(true) if v<max(true)];assert s['optimal_actions']==good and s['inferior_actions']==bad
        pairs=[(min(Q[i][a]-Q[i][b] for b in bad),a,i) for a in good for i in post];margin,a,i=min(pairs,key=lambda x:(-x[0],x[1],x[2]));assert (margin,a,i)==(s['direction_pointwise_margin'],s['direction_action'],s['direction_world']);repairs=[]
        assert [r['beta'] for r in s['unary']]==(['0','1/4','1/2','1','2','4','8','16'] if margin>0 else []);expected_nu+=8 if margin>0 else 0
        for r in s['unary']:
            theta=list(map(F,w['fit']['theta']))
            for j,k in enumerate(o[i]):theta[3*j+k]+=F(r['beta'])
            energy=[sum((theta[3*j+k] for j,k in enumerate(row)),F(0)) for row in o];shift=max(energy);exp=[enc(x-shift,'exp') for x in energy];zl=sum(x[0] for x in exp);zu=sum(x[1] for x in exp);flags=[]
            for b,saved in zip(bad,r['contrasts']):
                lo=sum((F(row[a]-row[b])*e[0 if row[a]>=row[b] else 1] for row,e in zip(Q,exp)),F(0));hi=sum((F(row[a]-row[b])*e[1 if row[a]>=row[b] else 0] for row,e in zip(Q,exp)),F(0));bounds=[x/z for x in (lo,hi) for z in (zl,zu)];assert min(bounds)<=F(saved['lower'])<=F(saved['upper'])<=max(bounds);flags.append(min(bounds)>0)
            assert all(flags)==r['correct_set_certified']
            el=eu=F(0)
            for j in range(len(o[0])):
                for k in range(3):
                    low=sum((e[0] for row,e in zip(o,exp) if row[j]==k),F(0))/zu;high=sum((e[1] for row,e in zip(o,exp) if row[j]==k),F(0))/zl;b=F(sum(o[x][j]==k for x in post),len(post));el=max(el,F(0) if low<=b<=high else min(abs(low-b),abs(high-b)));eu=max(eu,abs(low-b),abs(high-b))
            assert el<=F(r['marginal_error_lower'])<=F(r['marginal_error_upper'])<=eu
            mean=sum((energy[x] for x in post),F(0))/len(post);lr=enc(F(len(post)),'ln');lo=shift+enc(zl,'ln')[0]-mean-lr[1];hi=shift+enc(zu,'ln')[1]-mean-lr[0];assert lo<=F(r['KL_lower'])<=F(r['KL_upper'])<=hi
            if all(flags):repairs.append(r['beta'])
            nu+=1
        assert s['first_unary_beta']==(repairs[0] if repairs else None);q0=list(map(F,w['certificate']['q_exact']));P=[F(int(x in post),len(post)) for x in range(len(Q))];success=[]
        for r in s['joint']:
            lam=F(r['lambda']);q=[(1-lam)*x+lam*y for x,y in zip(q0,P)];assert sum(q)==1 and min(q)>=0
            for j in range(len(o[0])):
                for k in range(3):assert sum((p for row,p in zip(o,q) if row[j]==k),F(0))==F(sum(o[x][j]==k for x in post),len(post))
            values=[sum((p*row[a] for p,row in zip(q,Q)),F(0)) for a in range(len(Q[0]))];assert list(map(str,values))==r['values_exact'];flag=max(values[a] for a in good)>max(values[a] for a in bad);assert flag==r['correct_set_strict']
            if any(q[x]==0 for x in post):assert r['KL_interval'] is None
            else:
                logs=[enc(q[x],'ln') for x in post];lr=enc(F(len(post)),'ln');lo=-lr[1]-sum(x[1] for x in logs)/len(post);hi=-lr[0]-sum(x[0] for x in logs)/len(post);assert lo<=F(r['KL_interval'][0])<=F(r['KL_interval'][1])<=hi
            if flag:success.append(r['lambda'])
            nj+=1
        assert s['first_joint_lambda']==(success[0] if success else None);checked.append(item['file'])
    assert nu==expected_nu and nj==21
    (T/'results/verification.json').write_text(json.dumps({'known_cases':checked,'unary_candidates':nu,'joint_candidates':nj,'all_direction_interval_ranking_marginal_KL_checks_pass':True,'scope':'Separate algebra/65digit path; shared Decimal primitive, old payoff correctness inherited pending audit; not new replication.'},indent=2)+'\n');print('N29 separate checks pass',len(checked),nu,nj,flush=True)
if __name__=='__main__':main()
