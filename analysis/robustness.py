"""Temporal sensitivity and paired information budgets. Only aggregate statistics leave memory."""
from pathlib import Path
import sys,hashlib
import numpy as np
import pandas as pd
import duckdb
base=Path(__file__).resolve().parent
data=Path(sys.argv[1]) if len(sys.argv)>1 else base/'data'
out=base/'results'; out.mkdir(exist_ok=True)
db=duckdb.connect(config={'threads':4,'memory_limit':'4GB','preserve_insertion_order':False})
for ln in (base/'SHA256SUMS').read_text().splitlines():
    sha,name=ln.split()
    with (data/name).open('rb') as fh:
        assert hashlib.file_digest(fh,'sha256').hexdigest()==sha
    db.read_parquet(str(data/name)).create_view(name[5:-8])
q=db.sql
q("""create temp table events as
select user_key u, author_key a, r.time ts, r.time::date d, r.item_key i, r.source_row ix,
first_level_category_id::int k, second_level_category_id::int j, m.item_type='NORMAL' is_normal,
r.follow::int f, r.click::int y from rec_inter r join item_features m using(item_key)
where author_key>0""")
q("""create temp table searched as select distinct user_key u,author_key a from src_inter
join item_features using(item_key) where time::date<'2023-06-03' and author_key>0""")
def sample(start='2023-05-28',test='2023-06-03',alt='',fine=False):
    cond='and j>0' if fine else ''
    key='u,k,j' if fine else 'u,k'
    joint='and clicked' if alt=='joint' else ''
    excl='and (marked or not coalesce(marked_flag,false))' if alt=='joint' else ''
    hf='and f=0' if alt=='skip_flags' else ''
    join='anti join searched using(u,a)' if alt=='no_search' else ''
    first='qualify row_number() over(partition by u,a order by ts,i,ix)=1' if alt=='first' else ''
    rec='and seen' if alt=='repeat' else ''
    # All marking occurs before history starts. Previously observed sources for
    # both groups are required only in the repeat specification.
    q(f"""create or replace temp table h as with pairs as (
    select u,a, true as seen,bool_or(f=1) as marked_flag,bool_or(f=1 and y=1) clicked
    from events where d<'{start}' group by u,a),
    history as (select *, coalesce(marked_flag {joint},false) marked
    from events left join pairs using(u,a)
    where d>='{start}' and d<'{test}' and is_normal and k>0 {cond} {rec} {hf})
    select {key},countif(marked) m,countif(not marked) b,sum(y*marked::int) sm,
    sum(y*(not marked)::int) sb from history
    where true {excl}
    group by all having m>0 and b>0""")
    return q(f"""with target as (select * from events semi join (select distinct u from h) using(u)
    anti join (select distinct u,a from events where d<'{test}') using(u,a) {join}
    where d>='{test}' and is_normal and k>0 {cond} {first})
    select {key},m,b,sm,sb,count(*) n,sum(y) hits from target join h using({key})
    group by all order by {key}""").df()
def stats(x,name,alpha=1,common=False):
    pa=x.sm/x.m; pb=x.sb/x.b
    def loss(p,var=0): return x.n*(p*p+var)+x.hits*(1-2*p)
    def paired(a,b):
        z=pd.DataFrame(dict(u=x.u,n=x.n,left=a,right=b)).groupby('u').sum()
        return z.left/z.n,z.right/z.n
    def summary(tag,l,r):
        d=(l-r).to_numpy()
        rng=np.random.default_rng(30170)
        ci=np.quantile(rng.choice(d,(10000,len(d))).mean(axis=1),[.025,.975])
        rows.append(dict(design=tag,users=len(l),strata=len(x),targets=x.n.sum(),marked=x.m.sum(),
             unmarked=x.b.sum(),loss_left=l.mean(),loss_right=r.mean(),delta=d.mean(),
             lower=ci[0],upper=ci[1],left_better=(d < -1e-12).sum(),right_better=(d>1e-12).sum()))
    l,r=paired(loss((x.sm+x.sb+alpha)/(x.m+x.b+2*alpha)),loss((x.sb+alpha)/(x.b+2*alpha)))
    summary(name,l,r)
    if common:
        assert (x.b>=2).all()
        mix,other=paired(loss((1+pa+pb)/4,(pa*(1-pa)+pb*(1-pb))/16),
                         loss((1+2*pb)/4,2*pb*(1-pb)*(x.b-2)/(16*(x.b-1))))
        summary('two_records',mix,other)
        summary('change_in_delta',mix-other,l-r)
rows=[]
x=sample()
stats(x,'primary')
stats(x[x.b>=2],'common_full',common=True)
for a in (0,5):stats(x,'smooth_'+str(a),a)
for n in (2,5):stats(x[(x.m>=n)&(x.b>=n)],'minimum_'+str(n))
for tag in ['joint','repeat','skip_flags','first','no_search']:stats(sample(alt=tag),tag)
stats(sample(fine=True),'fine')
stats(sample(start='2023-05-27',test='2023-06-01'),'early')
stats(sample(start='2023-05-29',test='2023-06-05'),'late')
pd.DataFrame(rows).to_csv(out/'robustness.csv',index=False,float_format='%.10f')
print(pd.DataFrame(rows).to_string(index=False))
