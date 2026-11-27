"""Whole-integer namespace scan plus streaming root/state and audit checks."""
from lib26 import *
import re,subprocess
def main():
    out=TASK/'results';out.mkdir(exist_ok=True);aa=list(addresses());target_a={tuple(a) for a in aa};target_s={s for a in aa for s in states(a)};assert len(target_s)==6*len(aa)
    names=subprocess.check_output(['rg','--files',str(ENGINE/'experiments'),'-g','*seed*.jsonl','-g','*seed*.json'],text=True).splitlines();hits=[];na=ns=0
    def walk(x,name):
        nonlocal ns
        if isinstance(x,dict):
            for k,v in x.items():walk(k,name);walk(v,name)
        elif isinstance(x,list):
            for v in x:walk(v,name)
        elif isinstance(x,str) and re.fullmatch('[0-9a-f]{32}',x):
            ns+=1
            if x in target_s:hits.append({'file':name,'state':x})
    for name in names:
        check();p=Path(name)
        if TASK in p.parents or (R/'N27') in p.parents:continue
        if p.suffix=='.jsonl':
            for line in p.open(encoding='utf-8'):
                if not line.strip():continue
                d=json.loads(line);a=d.get('address');na+=bool(a)
                if a and tuple(map(int,a)) in target_a:hits.append({'file':name,'address':a})
                for s in d.get('states',d.get('root_and_5children_hex',[])):
                    ns+=1
                    if s in target_s:hits.append({'file':name,'state':s})
        else:walk(json.loads(p.read_text(encoding='utf-8-sig')),name)
    bases=list(BASES.values())+[2470000000,2480000000]
    pattern=r'(?<![0-9.])(?:'+('|'.join(map(str,bases)))+r')(?![0-9.])'
    proc=subprocess.run(['rg','--pcre2','-l',pattern,str(ROOT),'-g','*.py','-g','*.md','-g','*.json','-g','*.jsonl','-g','*.txt','-g','!**/N26/**','-g','!**/N27/**','-g','!.git/**'],capture_output=True,text=True)
    assert proc.returncode in (0,1),proc.stderr
    text=proc.stdout.splitlines();receipt={'utc':stamp(),'bases':BASES,'N27_bases':[2470000000,2480000000],'domain':DOMAIN,'n_roots_reserved':len(aa),'n_states_reserved':len(target_s),'n_prior_addresses':na,'n_prior_states':ns,'collisions':hits,'integer_token_files':text,'pass':not hits and not text,'scope':'Known repository records only; whole integer numeric tokens, excludes own new N26/N27 definitions. N27 reserved not drawn.'}
    save(out/'preflight.json',receipt);assert receipt['pass'],receipt
    with (out/'seed_addresses.jsonl').open('w') as f:
        for a in aa:f.write(json.dumps({'address':a,'states':states(a),'status':'reserved, actual consumed stages tracked separately'})+'\n')
    save(out/'seed_receipt.json',receipt);print({k:v for k,v in receipt.items() if k!='integer_token_files'},flush=True)
if __name__=='__main__':main()
