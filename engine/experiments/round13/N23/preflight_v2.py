"""Preserve literal false-positive receipt; verify actual integer tokens."""
import re,json
from lib23 import *

def main():
    original=TASK/'results/preflight.json';old=json.loads(original.read_text());assert not old['collisions']
    contexts=[];integer_hits=[]
    for b,paths in old['textual_hits'].items():
        pattern=re.compile(r'(?<![0-9.])'+b+r'(?![0-9.])')
        for name in paths:
            check();p=Path(name)
            for number,line in enumerate(p.open(encoding='utf-8'),1):
                if b not in line:continue
                if pattern.search(line):integer_hits.append({'path':name,'line':number})
                for m in re.finditer(b,line):contexts.append({'path':name,'line':number,'context':line[max(0,m.start()-50):m.end()+50]})
    result={'utc':stamp(),'original_receipt_sha256':sha(original),'original_pass':old['pass'],'recorded_address_state_collisions':old['collisions'],'literal_substrings':contexts,'integer_token_hits':integer_hits,'bases':BASES,'pass':not integer_hits,'scope':'Pre-data token boundary correction; original literal false-positive receipt preserved. Full old scan plus this hit classification; no scientific protocol change.'}
    save(TASK/'results/preflight_v2.json',result);assert result['pass']
    with (TASK/'results/seed_addresses.jsonl').open('w') as f:
        for a in intended():f.write(json.dumps({'address':a,'states':states(a),'status':'reserved, not necessarily consumed'})+'\n')
    save(TASK/'results/seed_receipt.json',result)
    print('Whole-integer token preflight passed; original literal failure retained',contexts,flush=True)
if __name__=='__main__':main()
