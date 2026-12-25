"""Run: put the unzipped dataset in raw/ then `python run.py`."""
import duckdb, json, re, numpy as np, pandas as pd
from scipy import stats
db=duckdb.connect(); db.execute(open('sql/01_clean.sql').read())
Q=lambda s: db.sql(s).df()
ans=[]
for block in re.split(r'^-- (?=Q\d)',open('sql/02_questions.sql').read(),flags=re.M)[1:]:
    title,sql=block.split('\n',1); r=Q(sql)
    ans.append({'q':title,'answer':'; '.join(', '.join(str(bool(v)).replace('True','night').replace('False','day') if k=='night' else f'{v:,.4f}'.rstrip('0').rstrip('.') if not isinstance(v,str) else v for k,v in row.items()) for row in r.to_dict('records')),'sql':sql.strip()})
o=Q('select * from orders'); e=Q('select * from exp')
o['band']=pd.cut(o.hour,[-1,3,5,11,16,21,23],labels=['00-04 Night','04-06','06-12','12-17','17-22','22-24']).astype(str)
o[['order_id','customer_id','store_id','city','ts','hour','band','week','night','post','grp','gmv','discount','delivery_fee','refund','ontime','net_revenue','rider_cost','store_cost','cm']].to_parquet('data/orders.parquet',compression='zstd',index=False)
# guard: every store-night has orders, so per-order store cost allocation is complete
assert abs(o.store_cost.sum()-2300*16*56)<1, 'store-nights with zero orders'
# experiment, intention-to-treat: every assigned user, zeros included
post=o[o.post]; nt=post[post.night]; idx=e.customer_id
per=lambda s: s.reindex(idx,fill_value=0).values
e['Pre-launch orders (balance)']=per(o[~o.post].groupby('customer_id').size())
e['Night conversion']=per(nt.groupby('customer_id').size().clip(upper=1))
e['Night orders per user']=per(nt.groupby('customer_id').size())
e['Day orders per user']=per(post[~post.night].groupby('customer_id').size())
e['All orders per user']=per(post.groupby('customer_id').size())
e['Night AOV (buyers)']=nt.groupby('customer_id').gmv.mean().reindex(idx).values
v=post.assign(v=post.net_revenue-post.rider_cost-7)
e['Night margin per user, before store cost']=per(v[v.night].groupby('customer_id').v.sum())
e['Total margin per user, before store cost']=per(v.groupby('customer_id').v.sum())
def test(col,f,c):
    d=f.mean()-c.mean(); se=(f.var()/len(f)+c.var()/len(c))**.5
    return dict(metric=col,free=f.mean(),control=c.mean(),lift_pct=100*d/c.mean(),ci_low=d-1.96*se,ci_high=d+1.96*se,p=stats.ttest_ind(f,c,equal_var=False).pvalue)
F,C=e[e.experiment_group=='free_delivery'],e[e.experiment_group=='control']
ex=pd.DataFrame([test(c,F[c].dropna(),C[c].dropna()) for c in e.columns[3:]]); ex.to_csv('data/experiment.csv',index=False)
srm=stats.chisquare([len(F),len(C)]).pvalue
W=[]
for w,x in nt.groupby('week'):
    n=per(x.groupby('customer_id').size()); r=test('w',pd.Series(n[e.experiment_group=='free_delivery']),pd.Series(n[e.experiment_group=='control']))
    W.append(dict(week=w-8,lift_pct=r['lift_pct'],low=100*r['ci_low']/r['control'],high=100*r['ci_high']/r['control'],p=r['p']))
W=pd.DataFrame(W); W.to_csv('data/weekly_lift.csv',index=False)
# 4-week forecast: linear trend + weekday effect, per city, back-tested on last 14 days
day=nt.groupby(['city',nt.ts.dt.normalize()]).size().rename('n').reset_index()
def fit(tr,dates):
    t=(tr.ts-tr.ts.min()).dt.days; b,a=np.polyfit(t,tr.n,1); s=(tr.n-(a+b*t)).groupby(tr.ts.dt.dayofweek).mean()
    return a+b*(dates-tr.ts.min()).days+s.reindex(dates.dayofweek).fillna(0).values
fc=[];err=[]
for c,x in day.groupby('city'):
    tr,te=x.iloc[:-14],x.iloc[-14:]; p=fit(tr,pd.DatetimeIndex(te.ts)); err+=list(np.abs(p-te.n)/te.n)
    fut=pd.date_range(x.ts.max()+pd.Timedelta('1D'),periods=28)
    fc+=[x.assign(kind='actual'),pd.DataFrame(dict(city=c,ts=fut,n=np.maximum(fit(x,fut),0),kind='forecast'))]
pd.concat(fc).to_csv('data/forecast.csv',index=False)
nu=set(nt.customer_id); day_post=post[~post.night]; pre=o[~o.post]
beh={k:[len(df[df.customer_id.isin(nu)])/len(nu), len(df[~df.customer_id.isin(nu)])/(len(e)-len(nu))] for k,df in [('before launch',pre),('since launch',day_post)]}
rows=lambda t:int(Q(f'select count(*) n from {t}').n[0])
spell=int(Q("select count(*) n from raw where city not in ('Mumbai','Bengaluru','Gurugram','Hyderabad')").n[0])
dq=[('Raw rows',rows('raw'),'-'),('UTC timestamps (legacy_pos)',ans[10]['answer'],'Added 5h30 before any night/day flag'),('Non-standard city spellings',spell,'Mapped to 4 city names'),
    ('Duplicate rows',rows('raw')-rows('dedup'),'Removed after time and city fix'),('Test order rows (after dedupe)',rows('dedup')-rows('real'),'Removed (is_test)'),
    ('Refund rows',int(Q("select count(*) n from real where status='REFUNDED'").n[0]),'Folded into parent order, not counted as orders'),
    ('Cancelled orders',int(Q("select count(*) n from real where status='CANCELLED'").n[0]),'Excluded'),('Final delivered orders',len(o),'-')]
ns,nc=16*56,len(nt)
facts=dict(srm=srm,mape=100*np.mean(err),beh=beh,orders_per_store_night=nc/ns,breakeven=2300/(v[v.night].v.mean()),
  night_loss=float(nt.cm.sum()),night_cm=float(nt.cm.mean()),night_cm_refund=float((nt.cm-nt.refund).mean()),day_cm=float(post[~post.night].cm.mean()),
  scen={g:float(v[v.night&(v.grp==g)].v.mean()-2300/((v.night&(v.grp==g)).sum()/(e.experiment_group==g).sum()*len(e)/ns)) for g in ['control','free_delivery']})
json.dump(dict(answers=ans,dq=dq,facts=facts),open('data/results.json','w'),default=str,indent=1)
for a in ans: print(a['q'],'=>',a['answer'])
print(ex.round(4).to_string()); print(W.round(3).to_string()); print(facts)
