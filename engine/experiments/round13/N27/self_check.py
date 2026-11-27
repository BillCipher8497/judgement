from lib27 import *
def main():
    # A statistical finite-space fixture, deliberately NOT a legal card game.
    owners=np.array([[0,0],[0,1],[1,0],[1,1]],np.uint8);post=np.array([0,3]);Q=np.array([[10,7],[0,7],[0,7],[10,7]],int)
    candidate={'theta':[0.]*6,'probabilities':[.25]*4,'choice_index':1}
    result=certify(owners,post,Q,candidate);assert result['classification']=='certified inferior ideal preference' and result['ideal_regret_lower_bound_exact']=='3'
    reversed_result=certify(owners,post,Q,dict(candidate,choice_index=0));assert reversed_result['classification']=='uncertified'
    tied=certify(owners,post,np.zeros((4,2),int),candidate);assert tied['classification']=='indifferent'
    save(TASK/'results/self_check.json',{'synthetic_positive_bad_ideal_case':result,'wrong_sign_rejected':True,'indifferent_separate':True,'scope':'Synthetic payoff matrix only, not a card-game discovery or stochastic sample.'})
    print('N27 synthetic positive/negative/indifferent certificate controls pass',flush=True)
if __name__=='__main__':main()
