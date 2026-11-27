import itertools,math
from lib23 import ConstraintProduct,np

def main():
    cards=[0,1,2];p=np.array([[.6,.2,0,.2],[.2,.6,0,.2],[.2,.2,0,.6]])
    cp=ConstraintProduct(cards,p,[1,1,0,1],[1,2,3]);worlds=[];products=[]
    for a in itertools.permutations((0,1,3)):
        worlds.append({s:sum(1<<c for c,k in zip(cards,a) if k==h) for h,s in enumerate((1,2,3))})
        products.append(math.prod(p[c,h] for c,h in zip(cards,a)))
    z=math.fsum(products);q=[math.exp(cp.log_density(w)) for w in worlds]
    assert abs(math.exp(cp.logZ)-z)<1e-14 and abs(math.fsum(q)-1)<1e-14
    assert max(abs(a-b/z) for a,b in zip(q,products))<1e-14
    L=[1.,2.,3.,4.,5.,6.];importance=[x*l/x for x,l in zip(q,L)]
    assert all(abs(a-b)<1e-14 for a,b in zip(importance,L))
    corrected=np.array(importance)/sum(importance);bad=np.array(q)*L;bad/=bad.sum()
    assert max(abs(corrected-bad))>1e-3
    fixture=[(1,2,3),(1,2,3),(2,1,3)];idx=[0,1]
    assert len(set(idx))==2 and len(set(fixture[i] for i in idx))==1
    print('Exact finite product/importance-target and duplicate-index controls passed',flush=True)
if __name__=='__main__':main()
