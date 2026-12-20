"""Paired Monte Carlo mechanism checks. No user records or platform code."""
from pathlib import Path
import csv
import numpy as np
from scipy.stats import t as student, binom


ROOT=Path(__file__).resolve().parent
POLICIES=('continue','hide_item','reset','future_only','exclude','global','exception','fixed','matched','no_return','frozen')
N,REPS,H,T=512,100,40,80
BASE=30170
# Shared streams across policies and parameter settings. Different replicates are independent.
def draws(seed):
    rng=np.random.default_rng(seed)
    r=rng.random((2,H+T,N))
    return tuple(r)
def prob(score,beta=5):
    return np.exp(beta*(score-.38))
def auc(pos,neg):
    return np.dot(pos,np.cumsum(neg)-.5*neg)
def check1():
    # Two synthetic response types, eight opportunities in each context.
    rows=[]
    for r in (0,.25,.5,.75,1):
        dist=[]
        for q in (.18,.55):
            x=binom.pmf(np.arange(9),8,q)
            y=binom.pmf(np.arange(9),8,q+(1-q)*r)
            dist.append((x,np.convolve(x,y)))
            pooled=np.clip(np.convolve(x,y)[6:].sum(),0,1)
            sep=x[3:].sum()
            rows.append(dict(support=r,base=q,pooled=pooled,separate=sep))
        for row in rows[-2:]:
            row.update(auc_separate=auc(dist[1][0],dist[0][0]),auc_pooled=auc(dist[1][1],dist[0][1]))
    return rows
def run(seed,r=.75,q=.18,beta=5,alpha=.1,leak=0.):
    u,v=draws(seed)
    a=np.zeros(N); b=np.zeros(N)
    for t in range(H):
        k=prob(a+b,beta)
        z=u[t]*(1.42+k)
        f=z<.42; j=(z>=.42)&(z<.42+k)
        a=(1-alpha)*a+alpha*(f&(v[t]<q+(1-q)*r))
        b=(1-alpha)*b+alpha*(j&(v[t]<q))
    # Policies begin after an external request. All histories enter, even when scores are low.
    P=len(POLICIES)
    i={key:idx for idx,key in enumerate(POLICIES)}
    A=np.repeat(a[None,:],P,0);B=np.repeat(b[None,:],P,0)
    A[[i['reset'],i['exclude']]]=0.
    B[i['reset']]=0.
    allow=np.ones((P,1));allow[[i['future_only'],i['exclude']]]=leak
    A[i['exclude']]=a*leak
    F=np.full((P,1),.42);F[i['global']]*=.2
    R=np.ones((P,1));R[i['global']]=.2;R[i['exception']]=.2;R[i['hide_item']]=.95
    out=np.empty((P,T,4))
    k_initial=prob(a+b,beta)
    allow_B=np.ones((P,1));allow_B[i["no_return"]]=0.
    for h in range(T):
        t=H+h
        raw=prob(A+B,beta)
        k=raw*R
        # Fixed policy locks the choice distribution to the neutral zero-score feed.
        k[i['fixed']]=prob(0,beta)
        k[i['frozen']]=k_initial
        # The matched renderer retains full scores but subtracts the same term locally.
        # Evaluate the simplified expression to avoid numerical cancellation.
        k[i['matched']]=prob(leak*A[i['matched']]+B[i['matched']],beta)
        if leak==0:
            assert np.array_equal(k[i['matched']],k[i['exclude']])
        z=u[t]*(1+F+k)
        f=z<F; j=(z>=F)&(z<F+k)
        out[:,h,0]=j.mean(axis=1)
        out[:,h,1]=f.mean(axis=1)
        out[:,h,2]=(A+B).mean(axis=1)
        out[:,h,3]=(raw/(1.42+raw)).mean(axis=1)
        # Conditional clicks. The additive increment due solely to support operates on friend posts.
        A=(1-alpha)*A+alpha*allow*(f&(v[t]<q+(1-q)*r))
        B=(1-alpha)*B+alpha*allow_B*(j&(v[t]<q))
    # construction checks for zero gain
    if beta==0: assert np.array_equal(out[i['continue'],:,:2],out[i['exclude'],:,:2])
    if leak==0: assert np.array_equal(out[i["matched"],:,:2],out[i["exclude"],:,:2])
    return out
def summarise(vals):
    vals=np.asarray(vals)
    m=vals.mean()
    e=student.ppf(.975,len(vals)-1)*vals.std(ddof=1)/np.sqrt(len(vals))
    return m,m-e,m+e
def write(fname,rows):
    with open(ROOT/fname,'w',newline='',encoding='utf-8') as h:
        dest=csv.DictWriter(h,fieldnames=list(rows[0]))
        dest.writeheader();dest.writerows(rows)
def main():
    write('classification.csv',check1())
    settings={'main':{},'no_support':{'r':0.},'low_support':{'r':.25},'mid_support':{'r':.50},
              'full_support':{'r':1.},'no_feedback':{'beta':0},'weak_feedback':{'beta':2},
              'strong_feedback':{'beta':8},'slow_decay':{'alpha':.035},'fast_decay':{'alpha':.25},
              'leak25':{'leak':.25},'leak50':{'leak':.50},'leak100':{'leak':1.},
              'higher_response':{'q':.45},'genuine_interest':{'q':.55}}
    # Calculate all 100 independent seed-level outcomes before aggregation.
    data=[];summary=[];traces=[];paired=[]
    windows={'early':slice(0,10),'full':slice(None),'late':slice(-20,None)}
    for name,kw in settings.items():
        X=np.array([run(seed,**kw) for seed in range(BASE,BASE+REPS)])
        if name=='leak100':assert np.array_equal(X[:,0],X[:,4])
        assert np.min(X)>=0 and np.max(X)<=1+1e-10
        assert (X[:,:,:,0]+X[:,:,:,1]<=1).all()
        for per,sl in windows.items():
            Y=X[:,:,sl,:].mean(axis=2)*100
            for j,pol in enumerate(POLICIES):
                for ss,vec in enumerate(Y[:,j]):
                    data.append(dict(scenario=name,window=per,policy=pol,seed=BASE+ss,other_topic_pct=vec[0],friend_pct=vec[1],score_x100=vec[2],probe_pct=vec[3]))
                for k,m in enumerate(('other_topic_pct','friend_pct','score_x100','probe_pct')):
                    mu,l,h=summarise(Y[:,j,k])
                    summary.append(dict(scenario=name,window=per,policy=pol,outcome=m,mean=mu,low=l,high=h))
                    for comp in ('continue','hide_item','future_only','exclude','fixed','no_return'):
                        z=POLICIES.index(comp)
                        if z==j:continue
                        mu,l,h=summarise(Y[:,j,k]-Y[:,z,k])
                        paired.append(dict(scenario=name,window=per,policy=pol,reference=comp,outcome=m,mean=mu,low=l,high=h))
        if name in ('main','higher_response','slow_decay'):
            for j,pol in enumerate(POLICIES):
                for h in range(T):
                    traces.append(dict(scenario=name,policy=pol,step=h+1,other_topic_pct=X[:,j,h,0].mean()*100,friend_pct=X[:,j,h,1].mean()*100,score_x100=X[:,j,h,2].mean()*100,probe_pct=X[:,j,h,3].mean()*100))
        print(name, X[:,:,:,:2].mean(axis=(0,2)).round(4).tolist(),flush=True)
    write('replicates.csv',data);write('estimates.csv',summary);write('differences.csv',paired);write('trajectories.csv',traces)
if __name__=='__main__':
    main()
