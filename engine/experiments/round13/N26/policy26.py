"""New additive NT-only policy; frozen existing N4/core policies unchanged."""
from lib26 import *
class BudgetPolicy(L.N4Policy):
    def __init__(self,likelihood,belief,method,base,g,folder):
        super().__init__(likelihood,'B',K=16,M=256,pimc_cards=3)
        self.arm=method;self.belief=belief;self.base_seed=base;self.g=g;self.folder=Path(folder);self.active=0;self.name=f'n26_{method}_independent_pilot'
    def play(self,info,legal,rng):
        if legal.bit_count()<=1:return legal.bit_length()-1
        if info.trump!=-1 or info.n_cards<3 or info.hand.bit_count()>3:return self.base.play(info,legal,rng)
        observation=L.detach(info);idx=self.active;assert idx<15;self.active+=1
        meta,raw,worlds=controlled(observation,self.arm,self.belief,self.bi.lik,[self.base_seed,DOMAIN,self.g,99,idx])
        tick=time.perf_counter();scores=self._scores(observation,legal,worlds);search=time.perf_counter()-tick;card=max(sorted(scores),key=lambda c:scores[c])
        path=self.folder/f'd{idx:02d}.json';path.parent.mkdir(parents=True,exist_ok=True);np.savez_compressed(path.with_suffix('.npz'),**raw)
        meta.update(info=L.dump(observation),legal=int(legal),chosen=int(card),scores={str(k):float(v) for k,v in scores.items()},search_seconds=search,decision_index=idx,hero=info.seat,raw_sha256=sha(path.with_suffix('.npz')))
        save(path,meta);return card
