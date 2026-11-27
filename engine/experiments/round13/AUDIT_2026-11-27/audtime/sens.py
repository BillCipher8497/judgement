import json,glob,sys,math,statistics,numpy as np
R=sys.argv[1];T={7:2.3646242515927893,15:2.13144954555983}
def ci(a):
    n=len(a);m=sum(a)/n;h=T[n-1]*statistics.stdev(a)/math.sqrt(n);return m,m-h,m+h
out={}
for t,keys in (('N26',['sampler_seconds']),('N28',['sampler_cpu_seconds','sampler_wall_seconds'])):
  for st in ('calibration','validation'):
    for k in keys:
      r=[];sc=sb=0;inv=[]
      for g in sorted(glob.glob(f'{R}/{t}/results/{st}/[0-9][0-9]')):
        rs=[json.load(open(p)) for p in glob.glob(g+'/r*.json')]
        c=sum(x[k] for x in rs if x['method']=='C');b=sum(x[k] for x in rs if x['method']=='B')
        r.append(c/b);inv.append(b/c);sc+=c;sb+=b
      lg=ci([math.log(x) for x in r])
      out[f'{t} {st} {k}']=dict(mean_ratio=ci(r),pooled=sc/sb,geo=[math.exp(x) for x in lg],inv_of_mean_BC=1/ci(inv)[0])
for k,v in out.items():print(k,{a:([round(x,4) for x in b] if isinstance(b,(list,tuple)) else round(b,4)) for a,b in v.items()})
json.dump(out,open(sys.argv[2],'w'),indent=1)
