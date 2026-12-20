"""Deterministic unit checks for Section 4.3, not an evaluation of a live recommender."""
from pathlib import Path
import csv,math
out=Path(__file__).resolve().parent/'results'
out.mkdir(exist_ok=True)
def dec(A,B,retain,read,beta):
    # A local decision reads only B. A direct decision reads the stored score.
    score=B+retain*A if read else B
    w=math.exp(beta*(score-.38))
    return w/(1.42+w), .42/(1.42+w)
cases=[('shared exclusion',0,True,True,5),
       ('feed-only match',1,False,True,5),
       ('partial exclusion',.25,False,True,5),
       ('both decisions mask A',1,False,False,5),
       ('unresponsive',1,True,True,0),
       ('unrestricted reference',1,True,True,5)]
A,B=.20,.10
rr=[]
for name,r,f,d,beta in cases:
    row={'implementation':name,'retained_A':r*A}
    for k,read in [('feed',f),('second',d)]:
        def run(a,b):return dec(a,b,r,read,beta)
        p,pf=run(A,B)
        row[k+'_A_gap_pp']=100*(p-run(0,B)[0])
        row[k+'_B_gap_pp']=100*(p-run(A,0)[0])
        row[k+'_F_percent']=100*pf
    row['status']=('inconclusive' if min(row[k+'_B_gap_pp'] for k in ['feed','second'])<=1.e-10
                   else 'detectable dependence' if max(abs(row[k+'_A_gap_pp']) for k in ['feed','second'])>1.e-10
                   else 'no dependence detected in tested outputs')
    rr.append(row)
assert rr[0]['status']==rr[3]['status'] and rr[0]['retained_A']!=rr[3]['retained_A']
assert rr[1]['feed_A_gap_pp']==0<rr[1]['second_A_gap_pp']
assert 0<rr[2]['second_A_gap_pp']<rr[1]['second_A_gap_pp']
assert rr[4]['status']=='inconclusive' and rr[5]['feed_A_gap_pp']>0
with (out/'replay_examples.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rr[0].keys());w.writeheader();w.writerows(rr)
