import duckdb, pandas as pd, numpy as np
from scipy import stats
con=duckdb.connect('zippto.duckdb',read_only=True)
o=con.execute('select * from orders').df(); e=con.execute('select * from exp').df()
sn=con.execute('select * from store_nights').df()
o['cm']=o.net_rev-o.rider-o.packaging
p=o[o.post].copy(); pre=o[~o.post]
# independent pandas check of headline numbers
night=p[p.is_night]
print("CHECK",len(o),round(100*len(night)/len(p),2),round((night.cm.sum()-sn.cost.sum())/len(night),2),round(p[~p.is_night].cm.mean(),2))
# unit economics: store cost allocated by store-night, so only the 00-04 band carries it
p['band']=pd.cut(p.hr,[-1,3,7,11,15,19,23],labels=['00-04','04-08','08-12','12-16','16-20','20-24'])
g=p.groupby(['city','band'],observed=True).agg(n=('cm','size'),net_rev=('net_rev','mean'),rider=('rider','mean'),pre_store=('cm','mean'),cm=('cm','sum'))
g['store']=0.0; sc=sn.groupby('city').cost.sum()
for c in sc.index: g.loc[(c,'00-04'),'store']=sc[c]
g['cm_per_order']=(g.cm-g.store)/g.n; g['store_per_order']=g.store/g.n
g=g.drop(columns=['cm','store']).round(2); g.to_csv('unit_economics.csv'); print(g.to_string())
t=g.reset_index(); 
a=p.groupby('band',observed=True).apply(lambda d:(d.cm.sum()-(sn.cost.sum() if d.name=='00-04' else 0))/len(d)); print(a.round(2))
print("breakeven orders/store-night",2300/night.cm.mean(),"actual",len(night)/len(sn), "night var cm",night.cm.mean(), night.groupby('grp').cm.mean())
# experiment: one row per assigned user
def agg(d,pref):
    return d.groupby('customer_id').agg(**{pref+'n':('cm','size'),pref+'gmv':('gmv','sum'),pref+'cm':('cm','sum')})
u=e.set_index('customer_id').join([agg(night,'n_'),agg(p[~p.is_night],'d_'),agg(p,'t_'),agg(pre,'pre_'),agg(pre[pre.is_night],'pren_')]).fillna(0)
u['conv']=(u.n_n>0)*1.0
c=pd.read_csv('data/customers.csv',parse_dates=['signup_date']).set_index('customer_id'); u=u.join(c)
u['tenure']=(pd.Timestamp('2026-09-28')-u.signup_date).dt.days
F=u.experiment_group=='free_delivery'; C=~F
print("SRM p",stats.binomtest(int(F.sum()),len(u),.5).pvalue,"city p",stats.chi2_contingency(pd.crosstab(u.city,u.experiment_group)).pvalue)
rows=[]
def diff(y):
    a,b=y[F],y[C]; d=a.mean()-b.mean(); se=np.sqrt(a.var()/len(a)+b.var()/len(b))
    return b.mean(),a.mean(),d,d-1.96*se,d+1.96*se,2*stats.norm.sf(abs(d/se))
def ratio(num,den):
    r={};v={}
    for k,m in (('f',F),('c',C)):
        x,y=u[num][m],u[den][m]; r[k]=x.sum()/y.sum(); v[k]=np.var(x-r[k]*y,ddof=1)/len(x)/y.mean()**2
    d=r['f']-r['c']; se=np.sqrt(v['f']+v['c']); return r['c'],r['f'],d,d-1.96*se,d+1.96*se,2*stats.norm.sf(abs(d/se))
def add(sec,name,res): rows.append((sec,name,*res))
for m in ['pre_n','pre_gmv','pren_n','tenure']: add('balance',m,diff(u[m]))
add('effect','night conversion (share with 1+)',diff(u.conv))
add('effect','night orders per user',diff(u.n_n))
add('effect','night orders per night orderer (post-treatment, descriptive)',ratio('n_n','conv'))
add('effect','day orders per user',diff(u.d_n))
add('effect','all orders per user',diff(u.t_n))
add('effect','night AOV',ratio('n_gmv','n_n'))
add('effect','day AOV',ratio('d_gmv','d_n'))
add('effect','night CM per night order, before store cost',ratio('n_cm','n_n'))
add('effect','night CM per user',diff(u.n_cm))
add('effect','day CM per user',diff(u.d_cm))
add('effect','total CM per user',diff(u.t_cm))
for m in ['n_n','t_cm']:
    th=np.cov(u[m],u.pre_n)[0,1]/u.pre_n.var(); add('cuped',m,diff(u[m]-th*(u.pre_n-u.pre_n.mean())))
res=pd.DataFrame(rows,columns=['section','metric','control','free','diff','ci_low','ci_high','p']); res.to_csv('experiment_results.csv',index=False); print(res.round(4).to_string(index=False))
# novelty
night['week']=((night.ts_ist-pd.Timestamp('2026-09-28')).dt.days//7)+1
w=night.groupby(['customer_id','week']).size().unstack(fill_value=0).reindex(u.index,fill_value=0)
wk=[]
for k in range(1,9):
    b,a,d,l,h,pv=diff(w[k]); wk.append((k,b,a,100*d/b,100*l/b,100*h/b))
wk=pd.DataFrame(wk,columns=['week','control','free','lift_pct','lo','hi']); wk.to_csv('weekly_lift.csv',index=False); print(wk.round(3).to_string(index=False))
slope=sum((k-4.5)*w[k] for k in range(1,9))/42
print("trend (diff in per-user weekly slope)",diff(slope))
# bonus: habit
print("stores per customer by night_enabled")
s=pd.read_csv('data/stores.csv'); x=o.merge(s[['store_id','night_enabled']],on='store_id')
sh=x.groupby('customer_id').night_enabled.mean(); print(sh.describe(), x.groupby('customer_id').store_id.nunique().describe())
u['night_user']=u.n_n>0
print(u.groupby('night_user')[['pre_n','d_n','t_n']].mean())
print("weekly"); o['wk']=(o.ts_ist-pd.Timestamp('2026-08-03')).dt.days//7+1
print(o.groupby(['wk','is_night']).size().unstack())
