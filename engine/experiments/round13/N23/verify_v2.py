"""Frozen reader + explicit reproduction of original approximate critical.

No broadened generic tolerance. ci_repair then independently reconstructs ALL
source clusters and accurate CIs in new files. Raw scientific inputs untouched.
"""
import importlib.util,math,json,hashlib
from pathlib import Path
T=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('n23_original_separate_reader',T/'verify.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)

def compare_original(a,saved):
    assert len(a)==8 and saved['n']==8
    mean=math.fsum(a)/8;se=math.sqrt(math.fsum((x-mean)**2 for x in a)/7)/math.sqrt(8)
    for key,value in [('mean',mean),('lower',mean-2.3646242510102993*se),('upper',mean+2.3646242510102993*se)]:
        assert abs(saved[key]-value)<2e-11*(1+abs(value)),('original CI does not reproduce',key,saved[key],value)

def main():
    frozen={str(T/p):hashlib.sha256((T/p).read_bytes()).hexdigest() for p in ('verify_v2.py','ci_repair.py')}
    (T/'results/correction_sources.json').write_text(json.dumps(frozen,indent=2)+'\n')
    r.compare_ci=compare_original
    r.main()
    import ci_repair
    ci_repair.main()
    print('Raw independent checks and accurate source-cluster CI correction pass',flush=True)
if __name__=='__main__':main()
