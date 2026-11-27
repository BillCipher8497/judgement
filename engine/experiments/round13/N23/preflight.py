"""Streaming collision audit; no game draw or fitted model."""
import json,subprocess
from lib23 import *

def main():
    out=TASK/'results';out.mkdir(exist_ok=True)
    addrs=list(intended());targets={tuple(a) for a in addrs};newstates={s for a in addrs for s in states(a)}
    assert len(newstates)==len(addrs)*6
    files=subprocess.check_output(['rg','--files',str(ROOT/'engine/experiments'),'-g','seed_addresses.jsonl','-g','seed_receipt.json'],text=True).splitlines()
    collisions=[];naddr=nstate=0
    for name in files:
        check();p=Path(name)
        if TASK in p.parents:continue
        if p.name!='seed_addresses.jsonl':continue
        for line in p.open(encoding='utf-8'):
            if not line.strip():continue
            d=json.loads(line);address=d.get('address');old=d.get('states',d.get('root_and_5children_hex',[]));naddr+=1;nstate+=len(old)
            if address and tuple(map(int,address)) in targets:collisions.append({'address':address})
            for s in old:
                if s in newstates:collisions.append({'state':s})
    textual={}
    for b in BASES.values():
        p=subprocess.run(['rg','-l','--fixed-strings',str(b),str(ROOT),'-g','*.py','-g','*.md','-g','*.txt','-g','*.json','-g','*.jsonl','-g','!**/N23/**','-g','!.git/**'],capture_output=True,text=True)
        assert p.returncode in (0,1),p.stderr
        textual[str(b)]=p.stdout.splitlines()
    result={'utc':stamp(),'bases':BASES,'n_intended_roots':len(addrs),'n_intended_root_and_child_states':len(newstates),'n_existing_address_records':naddr,'n_existing_state_records':nstate,'collisions':collisions,'textual_hits':textual,'pass':not collisions and not any(textual.values()),'scope':'Recorded repository journals and source-like base occurrences; no unknown external-use guarantee.'}
    save(out/'preflight.json',result)
    assert result['pass'],result
    with (out/'seed_addresses.jsonl').open('w') as f:
        for a in addrs:f.write(json.dumps({'address':a,'states':states(a),'status':'reserved, not all necessarily consumed'})+'\n')
    save(out/'seed_receipt.json',result)
    print({k:v for k,v in result.items() if k not in ('textual_hits',)},flush=True)
if __name__=='__main__':main()
