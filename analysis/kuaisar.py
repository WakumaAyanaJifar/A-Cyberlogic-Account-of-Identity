"""Exploratory checks on the KuaiSAR full Parquet mirror. Aggregate outputs only."""
from pathlib import Path
import sys,hashlib
import numpy as np
import duckdb
import pandas as pd
root=Path(__file__).resolve().parent
out=root/'results';out.mkdir(exist_ok=True)
data=Path(sys.argv[1]) if len(sys.argv)>1 else root/'data'
c=duckdb.connect(config={'threads':4,'memory_limit':'4GB','preserve_insertion_order':False})
for line in (root/'SHA256SUMS').read_text().splitlines():
    expected,filename=line.split()
    p=data/filename
    with p.open('rb') as h: assert hashlib.file_digest(h,'sha256').hexdigest()==expected, filename+' has changed'
    c.read_parquet(str(p)).create_view(p.stem[5:])
q=c.sql
s={}
def save(metrics,sql):
    row=q(sql).fetchone()
    assert len(metrics.split())==len(row)
    s.update(dict(zip(metrics.split(),row)))
for rel,expected in [('rec_inter',14605716),('src_inter',5059169),('item_features',6949990),('social_network',612)]:
    n,bad=q(f"select count(*),countif(synthetic) from {rel}").fetchone()
    assert n==expected and bad==0
    s[rel+'_rows']=n
assert q('select count(distinct item_key) from item_features').fetchone()[0]==s['item_features_rows']
save('users raw_follow_flags','select count(distinct user_key),sum(follow::int) from rec_inter')
save('graph_senders graph_recipients','select count(distinct user_key),count(distinct followed_user_key) from social_network')
save('graph_endpoints','select count(*) from (select user_key from social_network union select followed_user_key from social_network)')
q("""create temp table rec as select r.user_key u,r.item_key i,author_key a,first_level_category_id::integer c1,
second_level_category_id::integer c2, r.follow::tinyint f,r.click::tinyint y, r.time::date dt,
m.item_type='NORMAL' normal_item from rec_inter r join item_features m using(item_key)""")
save('rec_joined missing_author_code missing_level1 missing_level2', 'select count(*),countif(a=0),countif(c1=0),countif(c2=0) from rec')
save('graph_matching_rows graph_matching_users graph_matching_pairs',
     'select count(*),count(distinct u),count(distinct (u,a)) from rec join social_network s on u=s.user_key and a=s.followed_user_key')
save('user_author_id_overlap','select count(*) from (select distinct u from rec) x join (select distinct a from rec) y on x.u=y.a')
save('follow_flag_with_no_click','select countif(f=1 and y=0) from rec')
# Valid author in source window. The flag identifies a source marker, not tie onset or persistence.
q("""create temp table marked as select distinct u,a from rec where dt<'2023-05-28' and a>0 and f=1""")
save('marked_users marked_pairs','select count(distinct u),count(*) from marked')
q("""create temp table hist as select r.*,m.u is not null flagged from rec r left join marked m using(u,a)
where r.dt between '2023-05-28' and '2023-06-02' and r.a>0 and r.normal_item and r.c1>0""")
save('history_marked_rows history_marked_users','select count(*),count(distinct u) from hist where flagged')
# Only creators absent from this user's pre-test recommendation records qualify as target creators.
# No claim of unfamiliarity outside this log. Count search overlap for feasibility only.
q("""create temp table prior as select distinct u,a from rec where a>0 and dt<'2023-06-03'""")
q("""create temp table target as select r.u,r.a,r.c1,r.c2,r.y from rec r anti join prior p using(u,a)
where dt>='2023-06-03' and r.normal_item and r.c1>0 and r.a>0""")
q("""create temp table srch as select r.user_key u,author_key a,first_level_category_id::integer c1,
second_level_category_id::integer c2 from src_inter r join item_features m using(item_key)
where r.time::date>='2023-06-03' and r.item_type='VIDEO' and m.item_type='NORMAL' and m.author_key>0
and first_level_category_id::int>0""")
q('create temp table new_search as select r.* from srch r anti join prior p using(u,a)')
rows=[];matched=[]
def bootstrap(d):
    rng=np.random.default_rng(30170)
    draws=rng.choice(d,size=(10000,len(d)),replace=True).mean(axis=1)
    return np.quantile(draws,[.025,.975])
for depth,cat in [(1,'c1'),(2,'c1,c2')]:
    q(f"""create or replace temp table summary as select u,{cat},
    countif(flagged) nf,countif(not flagged) no_,sum(y*flagged::int) sf,sum(y*(not flagged)::int) so
    from hist where c{depth}>0 group by all having nf>=1 and no_>=1""")
    save(f'L{depth}_history_eligible_users L{depth}_history_eligible_strata','select count(distinct u),count(*) from summary')
    save(f'L{depth}_search_overlap_users L{depth}_search_overlap_rows',f'select count(distinct u),count(*) from new_search join summary using(u,{cat})')
    for minimum in (1,2,5):
        x=q(f"""select u,{cat},nf,no_,sf,so,count(*) n,sum(y) hits from target join summary using(u,{cat})
          where nf>={minimum} and no_>={minimum} group by all order by u,{cat}""").df()
        if len(x)==0: continue
        # Fixed information budget. Uniformly choose two records without replacement:
        # one from each group, or two from the unmarked group. Exact integration over draws.
        if minimum==1:
            z=x[x.no_>=2].copy()
            if len(z):
                pf=z.sf/z.nf; po=z.so/z.no_
                def expected_loss(mean_count,var_count):
                    p=(mean_count+1)/4
                    return z.hits*(1-p)**2+(z.n-z.hits)*p*p+z.n*var_count/16
                z['both']=expected_loss(pf+po,pf*(1-pf)+po*(1-po))
                z['two_other']=expected_loss(2*po,2*po*(1-po)*(z.no_-2)/(z.no_-1))
                v=z.groupby('u')[['both','two_other','n']].sum()
                gap=(v.both-v.two_other)/v.n
                lo,hi=bootstrap(gap.to_numpy())
                matched.append(dict(category_depth=depth,users=len(v),strata=len(z),
                    targets=int(z.n.sum()),one_each=(v.both/v.n).mean(),two_other=(v.two_other/v.n).mean(),
                    difference=gap.mean(),lower=lo,upper=hi))
        for a in [1.,0.,5.]:
            def prob(s,n):return (s+a)/(n+2*a)
            def loss(p):return x.hits*(1-p)**2+(x.n-x.hits)*p**2
            x['pool']=loss(prob(x.sf+x.so,x.nf+x.no_))
            x['other']=loss(prob(x.so,x.no_))
            x['marked']=loss(prob(x.sf,x.nf))
            x['hist_gap']=x.sf/x.nf-x.so/x.no_
            u=x.groupby('u').agg({'pool':'sum','other':'sum','marked':'sum','n':'sum','hits':'sum','hist_gap':'mean'})
            delta=(u.pool-u.other)/u.n
            lo,hi=bootstrap(delta.to_numpy())
            rows.append(dict(category_depth=depth,min_each=minimum,pseudocount=a,users=len(u),strata=len(x),
                target_records=int(u.n.sum()),hist_marked=int(x.nf.sum()),hist_other=int(x.no_.sum()),
                history_gap=float(u.hist_gap.mean()),user_mean_click=(u.hits/u.n).mean(),
                pooled_brier=(u.pool/u.n).mean(),other_brier=(u.other/u.n).mean(),marked_brier=(u.marked/u.n).mean(),
                pooled_minus_other=delta.mean(),lower=lo,upper=hi,
                pooled_better=int((delta < -1e-12).sum()),other_better=int((delta>1e-12).sum()),ties=int((abs(delta)<=1e-12).sum())))
pd.Series(s,name='value').rename_axis('metric').to_csv(out/'kuaisar_counts.csv')
pd.DataFrame(rows).to_csv(out/'kuaisar_transfer.csv',index=False,float_format='%.10f')
print(s,flush=True)
print(pd.DataFrame(rows).query("pseudocount == 1").to_string(index=False))

pd.DataFrame(matched).to_csv(out/'kuaisar_equal_budget.csv',index=False,float_format='%.10f')
print(pd.DataFrame(matched).to_string(index=False))
