from pathlib import Path
import pandas as pd, numpy as np
from itertools import combinations,product
from math import isclose
base=Path(__file__).resolve().parent/'results'
def read(fn):return pd.read_csv(base/(fn+'.csv'))
k=read('kuaisar_transfer')
r=k.iloc[0]
assert (r.users,r.strata,r.target_records)==(633,1076,86181)
assert np.allclose(k.pooled_brier-k.other_brier,k.pooled_minus_other)
assert (k.pooled_better+k.other_better+k.ties==k.users).all()
assert r.lower<0<r.upper and isclose(r.pooled_minus_other,-.0008137773,abs_tol=1e-8)
m=read('kuaisar_equal_budget')
assert (m.iloc[0].users,m.iloc[0].targets)==(624,86113)
assert np.allclose(m.one_each-m.two_other,m.difference)
# Check the variance correction for the two-history estimators by direct enumeration.
for f in ([1],[0,1],[1,1,1]):
 for o in ([1,0],[0,1,1],[1,1,0,0,0]):
  for y in [0,1]:
   a,b=np.mean(f),np.mean(o)
   def direct(pairs):return np.mean([((1+x+z)/4-y)**2 for x,z in pairs])
   assert np.isclose(direct(product(f,o)),((1+a+b)/4-y)**2+(a*(1-a)+b*(1-b))/16)
   assert np.isclose(direct(combinations(o,2)),((1+2*b)/4-y)**2+2*b*(1-b)*(len(o)-2)/(len(o)-1)/16)
t=read('threshold_calibration')
assert np.allclose(t.estimated_rho_BA,(1-t.estimated_rho_FPR+t.estimated_rho_sensitivity)/2)
assert (t.estimated_rho_BA-t.known_rho_BA<1.e-9).all()
assert (t.query('rho==0.75').known_rho_cutoff==10).all()
assert np.isclose(t.query('rho==0.75 and calibration_accounts==25').estimated_rho_BA.iloc[0],.873883,atol=.000001)
z=read('replay_examples')
assert z.iloc[0].feed_A_gap_pp==z.iloc[1].feed_A_gap_pp==0 and z.iloc[1].second_A_gap_pp>0
b=read('robustness').set_index('design')
assert len(b)==16 and b.index.is_unique
assert np.allclose(b.loss_left-b.loss_right,b.delta,atol=2e-10,rtol=0)
assert ((b.lower<b.delta)&(b.upper>b.delta)).all()
for key,depth,minimum,alpha in [('primary',1,1,1),('fine',2,1,1),('minimum_2',1,2,1),
                               ('minimum_5',1,5,1),('smooth_0',1,1,0),('smooth_5',1,1,5)]:
    q=k[(k.category_depth==depth)&(k.min_each==minimum)&(k.pseudocount==alpha)].iloc[0]
    assert np.allclose(q[['users','strata','target_records','hist_marked','hist_other','pooled_brier',
                          'other_brier','pooled_minus_other','lower','upper']].to_numpy(),
                       b.loc[key,['users','strata','targets','marked','unmarked','loss_left',
                                  'loss_right','delta','lower','upper']].to_numpy(),atol=2e-10,rtol=0)
u=b.loc['common_full']; v=b.loc['two_records']; w=b.loc['change_in_delta']
assert (u.users,u.strata,u.targets)==(v.users,v.strata,v.targets)==(624,1062,86113)
assert np.allclose(m.iloc[0][['one_each','two_other','difference','lower','upper']],
                   v[['loss_left','loss_right','delta','lower','upper']],rtol=0,atol=2e-10)
assert isclose(v.delta-u.delta,w.delta,abs_tol=2e-10)
assert u.delta<0<v.delta and w.lower<0<w.upper
assert b.index[b.upper<0].tolist()==['smooth_0']
assert (r.pooled_better,r.other_better)==(326,307)
assert round(100*r.history_gap,2)==-3.22
assert np.allclose(t.query("rho==0.75").estimated_rho_BA.to_numpy()[:3],[.8402796529,.8674085879,.8738826641])
assert len(z)==6 and z.status.iloc[4]=='inconclusive'
print('PASS. Published aggregates, paired contrasts, calibration and replay cases agree.')
