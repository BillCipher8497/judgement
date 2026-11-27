"""Reporting-only accurate t critical; originals and frozen sources untouched."""
import json,math,copy
from pathlib import Path
from scipy.stats import t
T=Path(__file__).resolve().parent
OLD=2.3646242510102993
NEW=float(t.ppf(.975,7))

def repaired(a,old,detail):
    m=math.fsum(a)/8;se=math.sqrt(math.fsum((x-m)**2 for x in a)/7)/math.sqrt(8)
    assert old['n']==8
    for key,value in [('mean',m),('lower',m-OLD*se),('upper',m+OLD*se)]:
        assert abs(old[key]-value)<2e-11*(1+abs(value)),('not the critical-value issue',key,old[key],value)
    d={'mean':m,'lower':m-NEW*se,'upper':m+NEW*se,'n':8,'CI':'paired source-game t95%df7, SciPy ppf; secondary unless primary'}
    detail.append({'max_endpoint_change':max(abs(d[k]-old[k]) for k in ('mean','lower','upper')),'standard_error':se})
    return d

def cell(stage,M,old,detail):
    rows=[json.loads(p.read_text()) for p in (T/'results'/stage).glob('*/r*.json')]
    ratios=[];values={k:[] for k in old['C_minus_B']}
    for g in range(8):
        b={r['round_index']:r for r in rows if r['g']==g and r['actual_method']=='B'}
        c={r['round_index']:r for r in rows if r['g']==g and r['actual_method']=='C' and r['effective_M']==M};assert b and set(b)==set(c)
        ratios.append(math.fsum(x['sampler_sec'] for x in c.values())/math.fsum(x['sampler_sec'] for x in b.values()))
        def val(x,k):
            if k=='ess_fraction':return x['ess']/x['effective_M']
            if k=='total_sec':return x['sampler_sec']+(x['search_sec'] or 0)
            return x[k]
        for k in values:
            parts=[val(c[r],k)-val(b[r],k) for r in b if val(c[r],k) is not None and val(b[r],k) is not None]
            values[k].append(math.fsum(parts)/len(parts) if parts else None)
    d=copy.deepcopy(old);d['sampler_ratio']=repaired(ratios,old['sampler_ratio'],detail)
    for k,a in values.items():
        if all(x is not None for x in a):d['C_minus_B'][k]=repaired(a,old['C_minus_B'][k],detail)
        else:assert old['C_minus_B'][k] is None
    return d

def main():
    out=T/'results/corrected';out.mkdir(exist_ok=True);details=[]
    cal=json.loads((T/'results/calibration.json').read_text());new=copy.deepcopy(cal)
    for key,old in cal['grid'].items():new['grid'][key]=cell('calibration',int(key),old,details)
    assert min(new['grid'],key=lambda k:(abs(new['grid'][k]['sampler_ratio']['mean']-1),int(k)))==str(cal['M_selected'])
    (out/'calibration.json').write_text(json.dumps(new,indent=2)+'\n')
    if cal['calibration_pass']:
        val=json.loads((T/'results/validation.json').read_text());v=copy.deepcopy(val);v['results']=cell('validation',val['selected_M'],val['results'],details);v['primary']=v['results']['C_minus_B']['selected_distinct_worlds'];ratio=v['results']['sampler_ratio']
        gate=.9<=ratio['mean']<=1.1 and ratio['lower']>=.8 and ratio['upper']<=1.2
        assert gate==val['equal_sampler_time_gate'];v['equal_sampler_time_gate']=gate
        assert (v['primary']['lower']<=0<=v['primary']['upper'])==(val['primary']['lower']<=0<=val['primary']['upper'])
        (out/'validation.json').write_text(json.dumps(v,indent=2)+'\n')
    receipt={'original_tcritical':OLD,'corrected_tcritical':NEW,'n_intervals':len(details),'maximum_endpoint_change':max(x['max_endpoint_change'] for x in details),'all_raw_cluster_means_match':True,'selection_gate_and_primary_sign_unchanged':True,'scope':'Reporting-only correction independently reconstructed from raw metadata. Original stats and frozen sources unchanged.'}
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt,flush=True)
if __name__=='__main__':main()
