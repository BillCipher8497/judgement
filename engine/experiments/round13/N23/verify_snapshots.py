"""Reconstruct first-eligible public snapshots from independently run traces."""
from lib23 import TASK,N,BASES,ROUNDS,check,save,Rules,Agent,ModelBidder,M_TA,TargetAwarePolicy,play_game,load,sha
from judgement.state import RoundState
from judgement.cards import parse_card,parse_suit
import json

def main():
    count=games=0
    for stage in ('calibration','validation'):
        directory=TASK/'results'/stage
        if not directory.exists():continue
        for g in range(N):
            check();p=directory/f'{g:02d}/snapshots.json';saved=json.loads(p.read_text());expected={s['round_index']:s for s in saved['snapshots']}
            agents=[Agent(ModelBidder(M_TA),TargetAwarePolicy()) for _ in range(4)]
            result=play_game(Rules(),agents,BASES[stage]+g,record_trace=True)
            found={}
            for rt in result.trace['rounds']:
                r=rt['round']
                if r not in ROUNDS:continue
                hands=[sum(1<<parse_card(c) for c in hand) for hand in rt['hands']]
                st=RoundState(Rules(),rt['n_cards'],parse_suit(rt['trump']),rt['dealer'],hands)
                for player,bid in rt['bids']:
                    assert st.to_act==player;st.apply_bid(bid)
                for player,card in rt['plays']:
                    assert st.to_act==player
                    legal=st.legal_cards()
                    if r not in found and player==g%4 and st.hands[player].bit_count()<=3 and legal.bit_count()>1:
                        found[r]=True;assert r in expected
                        obs=st.info_state(player).snapshot();old=load(expected[r]['info'])
                        for key in expected[r]['info']:
                            assert getattr(obs,key)==getattr(old,key),(stage,g,r,key)
                        assert legal==expected[r]['legal'];count+=1
                    st.apply_card(parse_card(card))
            assert set(found)==set(expected)
            assert set(saved['missing_round_indices'])==set(ROUNDS)-set(found)
            games+=1;save(TASK/'results/snapshot_replay_progress.json',{'source_games':games,'observations':count})
    save(TASK/'results/snapshot_replay.json',{'source_games':games,'observations':count,'first_eligible_observations_match':True,'scope':'Separate fresh baseline trace and public-history reconstruction on the same declared seeds; not new experimental draws or external validation.'})
    print('Independent baseline trace/firstness replay passed',games,count,flush=True)
if __name__=='__main__':main()
