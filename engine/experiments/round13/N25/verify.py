"""Separate reader: no optimiser, QR, primary entropy/interval code imports."""
from decimal import Decimal, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as F
from pathlib import Path
import json,sys,os,time,hashlib
import numpy as np
TASK=Path(__file__).resolve().parent

def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def enc(x,op):
    x=F(x)
    with localcontext() as c:
        c.prec=75;c.rounding=ROUND_FLOOR;low=Decimal(x.numerator)/Decimal(x.denominator)
        c.rounding=ROUND_CEILING;high=Decimal(x.numerator)/Decimal(x.denominator)
        # exp/ln themselves are correctly rounded to nearest, independent of rounding.
        return F(getattr(low,op)().next_minus()),F(getattr(high,op)().next_plus())

def main():
    frozen=json.loads((TASK/'results/sources.json').read_text())
    for group in frozen.values():
        assert all(h(Path(p))==v for p,v in group.items())
    selection=json.loads((TASK.parent/'N22/results/selection.json').read_text())
    count={'contexts':0,'relevant':0,'certified_relevant':0,'uncertified_relevant':0,'indifferent':0,'fallback_P':0}
    for tag,s in selection.items():
        for kid in s['indices']:
            assert time.time()<float(os.environ['JUDGEMENT_JOB_DEADLINE'])
            r=json.loads((TASK/'results'/tag/f'{kid:07d}.json').read_text())
            with np.load(TASK.parent/'N22/results'/tag/f'{kid:07d}.npz',allow_pickle=False) as f:
                owners=f['owners'];post=f['posterior'];Q=f['Q']
            q=list(map(F,r['q_exact']));assert len(q)==len(owners) and min(q)>=0 and sum(q)==1
            for c in range(owners.shape[1]):
                for k in range(3):
                    assert sum((p for p,w in zip(q,owners) if int(w[c])==k),F(0))==F(sum(int(owners[int(i),c])==k for i in post),len(post))
            old=json.loads((TASK.parent/'N24/results'/tag/f'{kid:07d}_default.json').read_text());theta=list(map(F,old['theta']))
            energy=[sum((theta[3*c+int(k)] for c,k in enumerate(w)),F(0)) for w in owners];shift=max(energy)
            terms=[enc(e-shift,'exp') for e in energy]
            zl=sum(t[0] for t in terms);zu=sum(t[1] for t in terms)
            lo=shift+enc(zl,'ln')[0];hi=shift+enc(zu,'ln')[1]
            ebar=sum((energy[int(i)] for i in post),F(0))/len(post)
            entlo=enthi=F(0)
            for p in q:
                if p:
                    pl,pu=enc(p,'ln');entlo-=p*pu;enthi-=p*pl
            gl=lo-ebar-enthi;gu=hi-ebar-entlo
            assert gl<=F(r['entropy_gap_lower_exact'])<=F(r['entropy_gap_upper_exact'])<=gu
            assert gu>=0
            true=[F(sum(int(v) for v in Q[post,a]),len(post)) for a in range(Q.shape[1])]
            assert list(map(str,true))==r['true_values_exact']
            action=r['selected_action'];assert action==old['choice_index'] and true[action]==max(true)
            inferior=[i for i,v in enumerate(true) if v<max(true)]
            assert bool(inferior)==r['decision_relevant'] and len(inferior)==len(r['comparisons'])
            allpass=True
            for i,saved in zip(inferior,r['comparisons']):
                d=[int(v[action])-int(v[i]) for v in Q]
                nl=sum((F(v)*t[0 if v>=0 else 1] for v,t in zip(d,terms)),F(0))
                nu=sum((F(v)*t[1 if v>=0 else 0] for v,t in zip(d,terms)),F(0))
                ratios=[n/z for n in (nl,nu) for z in (zl,zu)];low=min(ratios);upper=max(ratios);width=max(d)-min(d)
                assert low<=F(saved['contrast_lower_exact'])<=F(saved['contrast_upper_exact'])<=upper
                assert F(saved['range_exact'])==width and saved['inferior_action_index']==i
                flag=low>0 and 2*low*low>width*width*gu
                assert flag==saved['certified'];allpass &= flag
            certified=bool(inferior) and allpass;assert certified==r['certified_relevant']
            count['contexts']+=1;count['relevant']+=bool(inferior);count['indifferent']+=not inferior
            count['certified_relevant']+=certified;count['uncertified_relevant']+=bool(inferior) and not certified
            count['fallback_P']+=r['attempts'][-1]['alpha_exact']=='1'
            (TASK/'results/verification_progress.json').write_text(json.dumps(count,indent=2)+'\n')
    expected=json.loads((TASK/'results/complete.json').read_text());assert expected['counts']==count
    (TASK/'results/verification.json').write_text(json.dumps({'counts':count,'all_exact_moments_and_independent_75digit_bounds_pass':True,'limitation':'Shares correctly-rounded Decimal exp/ln primitive; not an external investigator; proof pending external audit.'},indent=2)+'\n')
    print('Separate exact-moment / 75-digit entropy-decision reader passed',count,flush=True)

if __name__=='__main__':main()
