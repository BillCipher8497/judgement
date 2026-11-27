"""Reuse read-only N26 registry auditor with explicit new constants/output."""
from lib28 import *
def main():
    spec=importlib.util.spec_from_file_location('n28_registry_auditor',R/'N26/preflight.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    # Its static extra N27 reservation is intentional old data: suppress it by
    # a new local implementation below, not by changing the frozen file.
    import subprocess,re
    aa=list(addresses());ta={tuple(a) for a in aa};ts={s for a in aa for s in B.states(a)};assert len(ts)==len(aa)*6;hits=[];na=ns=0
    def walk(v,p):
        nonlocal ns
        if isinstance(v,dict):
            for k,x in v.items():walk(k,p);walk(x,p)
        elif isinstance(v,list):
            for x in v:walk(x,p)
        elif isinstance(v,str) and re.fullmatch('[0-9a-f]{32}',v):
            ns+=1
            if v in ts:hits.append({'path':p,'state':v})
    names=subprocess.check_output(['rg','--files',str(ENGINE/'experiments'),'-g','*seed*.json','-g','*seed*.jsonl'],text=True).splitlines()
    for name in names:
        check();p=Path(name)
        if TASK in p.parents:continue
        if p.suffix=='.jsonl':
            for line in p.open():
                if not line.strip():continue
                d=json.loads(line);a=d.get('address');na+=bool(a)
                if a and tuple(a) in ta:hits.append({'path':name,'address':a})
                for s in d.get('states',d.get('root_and_5children_hex',[])):
                    ns+=1
                    if s in ts:hits.append({'path':name,'state':s})
        else:walk(json.loads(p.read_text(encoding='utf-8-sig')),name)
    pattern=r'(?<![0-9.])(?:'+('|'.join(map(str,BASES.values())))+r')(?![0-9.])';proc=subprocess.run(['rg','--pcre2','-l',pattern,str(ROOT),'-g','*.py','-g','*.md','-g','*.txt','-g','*.json','-g','*.jsonl','-g','!**/N28/**','-g','!.git/**'],capture_output=True,text=True);assert proc.returncode in (0,1),proc.stderr
    result={'utc':stamp(),'bases':BASES,'domain':DOMAIN,'roots_reserved':len(aa),'states_reserved':len(ts),'prior_addresses':na,'prior_states':ns,'collisions':hits,'integer_token_hits':proc.stdout.splitlines(),'pass':not hits and not proc.stdout.strip(),'scope':'Known recorded repository roots/states and integer namespaces only; CPU budget, no policy games.'};save(TASK/'results/preflight.json',result);assert result['pass'],result
    with (TASK/'results/seed_addresses.jsonl').open('w') as f:
        for a in aa:f.write(json.dumps({'address':a,'states':B.states(a)})+'\n')
    save(TASK/'results/seed_receipt.json',result);print(result,flush=True)
if __name__=='__main__':main()
