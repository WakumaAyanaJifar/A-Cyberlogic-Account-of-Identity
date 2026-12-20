"""Exact finite-calibration extension of Table 3. No human estimates."""
from pathlib import Path
import numpy as np
from scipy.stats import binom
import pandas as pd
out=Path(__file__).resolve().parent/'results'
out.mkdir(exist_ok=True)
ql,qh=.18,.55
k=np.arange(9)
def count_dist(q,rho):
    return np.convolve(binom.pmf(k,8,q),binom.pmf(k,8,q+(1-q)*rho))
def metrics(r):
    low,high=count_dist(ql,r),count_dist(qh,r)
    fpr=np.r_[np.cumsum(low[::-1])[::-1],0]
    sens=np.r_[np.cumsum(high[::-1])[::-1],0]
    return fpr,sens,(1-fpr+sens)/2
def optimum(b):
    return np.flatnonzero(b>=np.max(b)-1e-12)[0]
rows=[]
for n in [1,5,25,100,500]:
    # n independent known-low accounts, 8 opportunities from followed sources each.
    # Both type-specific q's are known. Use an independent calibration count
    # to learn the one support parameter shared across types.
    y=np.arange(8*n+1)
    rho_est=np.clip((y/(8*n)-ql)/(1-ql),0,1)
    tau=np.array([optimum(metrics(r)[2]) for r in rho_est])
    for r in [0,.25,.5,.75,1]:
        f,s,b=metrics(r)
        truth=optimum(b)
        freq=binom.pmf(y,8*n,ql+(1-ql)*r)
        assert np.isclose(freq.sum(),1)
        row=dict(rho=r,calibration_accounts=n,fixed_BA=b[6],known_rho_cutoff=truth,
                 known_rho_BA=b[truth],estimated_rho_BA=freq@b[tau],estimated_rho_FPR=freq@f[tau],
                 estimated_rho_sensitivity=freq@s[tau],same_cutoff_probability=freq@(tau==truth))
        rows.append(row)
x=pd.DataFrame(rows)
x.to_csv(out/'threshold_calibration.csv',index=False,float_format='%.10f')
print(x[x.rho==.75].to_string(index=False))
print(x.pivot(index='rho',columns='calibration_accounts',values='estimated_rho_BA'))
