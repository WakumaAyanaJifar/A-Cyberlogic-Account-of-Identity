"""Independent enumerations and invariance checks for the manuscript."""
import csv,math
from pathlib import Path
from collections import defaultdict
import numpy as np
import experiment as ex
p=Path(__file__).resolve().parent
def rows(f):
    with open(p/f,encoding="utf8") as h:
        return list(csv.DictReader(h))
def mass(p,k):return math.comb(8,k)*p**k*(1-p)**(8-k)
def pool(q,r):
    res=[0.]*17
    for i in range(9):
        for j in range(9):
            res[i+j]+=mass(q,i)*mass(q+(1-q)*r,j)
    return res
def run():
    tab=rows("classification.csv")
    checks=[]
    for r in [0,.25,.50,.75,1]:
        low, high=pool(.18,r),pool(.55,r)
        roc=sum(high[i]*low[j]*((i>j)+.5*(i==j)) for i in range(17) for j in range(17))
        for q,v in [(.18,low),(.55,high)]:
            rec=next(x for x in tab if float(x['base'])==q and float(x['support'])==r)
            assert abs(sum(v[6:])-float(rec['pooled']))<1e-12
            assert abs(roc-float(rec['auc_pooled']))<1e-12
            assert abs(sum(mass(q,i) for i in range(3,9))-float(rec['separate']))<1e-12
        choices=[(.5*(sum(low[:k])+sum(high[k:])),k) for k in range(18)]
        ba,cut=max(choices)
        checks.append(dict(support=r,optimal_threshold=cut,false_positive=sum(low[cut:]),sensitivity=sum(high[cut:]),balanced_accuracy=ba))
    ex.write('calibration.csv',checks)
    R=rows("replicates.csv")
    assert len(R)==15*11*3*100
    grouped=defaultdict(list)
    for a in R:grouped[a['scenario'],a['window'],a['policy']].append(a)
    for key,v in grouped.items():
        assert [int(a['seed']) for a in v]==list(range(30170,30270))
        s,w,k=key
        if k=='exclude':
            v2=grouped[s,w,'matched']
            for a,b in zip(v,v2):
                for col in ['other_topic_pct','friend_pct']:
                    assert abs(float(a[col])-float(b[col]))<1e-11
    for a in rows('differences.csv'):
        v1,v2=[grouped[a['scenario'],a['window'],a[k]] for k in ('policy','reference')]
        d=[float(x[a['outcome']])-float(y[a['outcome']]) for x,y in zip(v1,v2)]
        avg=math.fsum(d)/100
        half=1.9842169515*math.sqrt(math.fsum((x-avg)**2 for x in d)/9900)
        for k,expected in zip(('mean','low','high'),(avg,avg-half,avg+half)):
            assert abs(expected-float(a[k]))<1e-8
    rng=np.random.default_rng(22)
    a,b=rng.random((2,5000))
    w=ex.prob(a+b); v=ex.prob(b)
    assert np.allclose(w*np.exp(-5*a),v)
    assert np.all(w/(1.42+w)>v/(1.42+v))
    print('PASS: classification, paired intervals, policy equivalence, probe inequality and seed coverage.')
if __name__=='__main__':run()
