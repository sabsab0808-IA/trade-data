# Apprentissage semaine par semaine. Usage : m1.py dev | m1.py examen SORTIE PART
import pandas as pd,numpy as np,lightgbm as lgb,sys,time
D='/root/w/data/';J=86400000;H=3600000;D0=1787529600000;A0=D0-11*J
d=pd.read_parquet(D+'sit.parquet')
k=pd.read_parquet(D+'curve.parquet').drop_duplicates('pid');d=d.merge(k,on='pid',how='left');assert (d.tg.isna()|(d.tg<=d.t)).mean()>.99
d.loc[d.tg>d.t,[x for x in k.columns if x!='pid']]=np.nan
g=np.sort(k.tg.values);d['m_dipl']=np.searchsorted(g,d.t)-np.searchsorted(g,d.t-J);d=d[d.t>=A0].sort_values(['t','pid']).reset_index(drop=True)
X=[x for x in d.columns if x not in('pid','t','tg','p0','p15','p60','pB','tB','n15','n60','nB','b15','b60','bB')];SW=[x for x in X if not x.startswith('w_')]
DUR={'15':15*60000,'60':H,'B':2*H}
def appr(a,y,X,obj='regression'):
    return lgb.train(dict(objective=obj,learning_rate=.03,num_leaves=31,min_data_in_leaf=500,feature_fraction=.6,bagging_fraction=.7,bagging_freq=1,lambda_l2=10,max_bin=127,num_threads=4,seed=7,verbose=-1),lgb.Dataset(a[X].astype('float32'),y),300)
def sans_double(s,k):
    s=s.sort_values('t');fin={};o=[]
    for i,p,t,tb in zip(s.index,s.pid,s.t,s.tB):
        if t>=fin.get(p,0): o.append(i);fin[p]=(tb if k=='B' else t+20000+DUR[k])+20000
    return s.loc[o]
def semaine(f,k,X):
    a=d[(d.t>=A0)&(d.t<f-3*J-3*H)];v=d[(d.t>=f-3*J)&(d.t<f-3*H)];x=d[(d.t>=f)&(d.t<f+7*J)].copy()
    m=appr(a,a['n'+k].clip(upper=1),X);pv=m.predict(v[X].astype('float32'));x['s']=m.predict(x[X].astype('float32'));x['rang']=1-np.searchsorted(np.sort(pv),x.s)/len(pv)
    return x,m,pv
def bilan(x,c):
    if len(x)<2: return dict(n=len(x))
    m=x[c].mean();r=(x[c]-m).groupby(x.t//J).sum();n=len(r);se=np.sqrt((r**2).sum()*n/max(n-1,1))/len(x);b='b'+c[1:]
    return dict(n=len(x),jetons=x.pid.nunique(),jours=n,net=100*m,et=100*se,brut=100*x[b].mean(),gagn=100*(x[c]>0).mean(),moins50=100*(x[c]<-.5).mean(),sans3=100*x[c].sort_values()[:-3].mean())
pd.set_option('display.width',250)
if __name__=='__main__':
    print(len(d),'situations',d.pid.nunique(),'jetons',len(X),'mesures')
    if sys.argv[1]=='dev':
        R=[]
        for k in('15','60','B'):
            q=pd.concat([semaine(D0+i*7*J,k,X)[0].assign(sem=i) for i in range(3)]);R.append(dict(s=k,part='témoin',**bilan(q,'n'+k)))
            for p in(.01,.003,.001): R.append(dict(s=k,part=p,**bilan(sans_double(q[q.rang<=p],k),'n'+k)))
        r=pd.DataFrame(R);r['choix']=r.net-r.et;print(r.round(2).to_string())
    else:
        k,p=sys.argv[2],float(sys.argv[3]);n='n'+k
        q=pd.concat([semaine(D0+i*7*J,k,X)[0].assign(sem=i) for i in(3,4,5)]);s=sans_double(q[q.rang<=p],k);q.to_parquet(D+'examen.parquet')
        r=bilan(s,n);print('bas',r['net']-2.85*r['et'],'par semaine',s.groupby('sem')[n].agg(['mean','size']).round(4).to_dict())
        z=pd.concat([semaine(D0+i*7*J,k,SW)[0].assign(sem=i) for i in(3,4,5)]);z=sans_double(z[z.rang<=p],k)
        print(pd.DataFrame({'modèle':r,'sans portefeuilles':bilan(z,n),'témoin':bilan(q,n)}).T.round(2).to_string())
        q['tranche']=pd.cut(q.rang,[-1,.003,.01,.03,.1,.25,.5,.75,.9,1.01]);print(q.groupby('tranche',observed=True).apply(lambda x:pd.Series({**bilan(x,n),'rug60':100*(x.b60<-.5).mean(),'net60':100*x.n60.mean()}),include_groups=False).round(2).to_string())
        m=semaine(D0+35*J,k,X)[1];i=pd.Series(m.feature_importance('gain'),X);print((100*i/i.sum()).nlargest(20).round(1).to_dict(),'part copie',round(100*i[[x for x in X if x[:2]=='w_']].sum()/i.sum(),1))
