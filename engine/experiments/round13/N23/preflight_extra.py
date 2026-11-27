"""Additional audit of non-journal seed audit JSONs (no game draws)."""
import json,re,subprocess
from lib23 import *

def main():
    targets={s for a in intended() for s in states(a)};hits=[];checked=0;files=[]
    names=subprocess.check_output(['rg','--files',str(ENGINE/'experiments'),'-g','*seed*.json','-g','!**/N23/**'],text=True).splitlines()
    def walk(x,path):
        nonlocal checked
        if isinstance(x,dict):
            for key,v in x.items():walk(key,path);walk(v,path)
        elif isinstance(x,list):
            for v in x:walk(v,path)
        elif isinstance(x,str) and re.fullmatch('[0-9a-f]{32}',x):
            checked+=1
            if x in targets:hits.append({'file':str(path),'state':x})
    for name in names:
        check();p=Path(name);walk(json.loads(p.read_text(encoding='utf-8-sig')),p);files.append({'path':str(p),'sha256':sha(p)})
    save(TASK/'results/preflight_extra.json',{'utc':stamp(),'n_state_values_checked':checked,'files':files,'collisions':hits,'pass':not hits,'scope':'Non-journal seed audit JSONs supplement streaming address/state journal audit; same known-record limitation.'})
    assert not hits
    print('Additional non-journal seed-state audit passed',checked,'recorded states',flush=True)
if __name__=='__main__':main()
