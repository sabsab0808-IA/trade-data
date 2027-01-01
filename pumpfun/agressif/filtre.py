"""Essai du filtre anti-rug (FILTRE.md). Usage : filtre.py DOSSIER prepare | examen"""
import sys,json,numpy as np,numba as nb,simule as Z,simule2 as Y,etapes as E
X='r5 v5 r60 v60 r1440 v1440 mc age n5 achn5 heure'.split()
@nb.njit
def mesures(S,C,cv,cn,cb,t):
    """état du pool à la fin de la tranche t, rien après"""
    i=np.searchsorted(S,t,side='right')-1;p=C[i];age=(t+1-S[0])/4.;F=np.full(11,np.nan)
    for u,d in ((0,20),(2,240),(4,5760)):
        z=np.searchsorted(S,t-d,side='right')-1
        if z>=0: F[u]=p/C[z]-1
        F[u+1]=cv[i+1]-cv[z+1]
        if d==20: F[8]=cn[i+1]-cn[z+1];F[9]=(cb[i+1]-cb[z+1])/(F[8]+1e-9)
    F[6]=p*1e9;F[7]=age;F[10]=((t+1)*15//3600)%24
    return F
@nb.njit
def cumul(x):
    y=np.zeros(len(x)+1);y[1:]=np.cumsum(x);return y
@nb.njit
def situations(deb,fin,s,c,v,n,nb_,hi):
    out=[];M=8./60
    for p in range(len(deb)):
        a,b=deb[p],fin[p];S=s[a:b];C=c[a:b];cv=cumul(v[a:b]);cn=cumul(n[a:b]);cb=cumul(nb_[a:b]);der=-1;i=0
        for i in range(b-a):
            t=(S[i]//4)*4+3
            if (i+1<b-a and S[i+1]<=t) or t//40==der or t-S[0]<40 or t>=hi or C[i]*1e9<1000: continue
            F=mesures(S,C,cv,cn,cb,t)
            if F[1]<20: continue
            der=t//40;q=lambda x:C[np.searchsorted(S,x,side='right')-1];k=Z.achat(q(t+2),M);r=np.zeros(15);r[:11]=F;r[11]=Z.vente(q(t+244),k)/M-1;r[12]=q(t+244)/q(t+2)-1;r[13]=t;r[14]=p;out.append(r)
    return out
def exporte(m,q,w,pv,d):
    def f(n):
        if 'leaf_value' in n: return round(n['leaf_value'],6)
        assert n['decision_type']=='<=';return [n['split_feature'],float(f"{n['threshold']:.9g}"),int(n['default_left']) if n['missing_type']=='NaN' else 2,f(n['left_child']),f(n['right_child'])]
    json.dump(dict(mesures=X,refus25=float(q),arbres=[f(x['tree_structure']) for x in m.dump_model()['tree_info']]),open(f'{d}/filtre.json','w'),separators=(',',':'))
    i=np.random.default_rng(1).choice(len(w),400,replace=False);json.dump([[[None if np.isnan(y) else float(y) for y in np.float32(w[k,:11])],float(pv[k])] for k in i],open(f'{d}/filtre_parite.json','w'))
def charge(d):
    import duckdb
    D=Z.donnees(d);x=duckdb.connect().sql(f"select coalesce(n.n,0) n,coalesce(n.nb,0) nb,n.n is null abs from '{d}/t.parquet' t left join '{d}/n.parquet' n using(pid,s) order by t.pid,t.s").fetchnumpy();assert len(x['n'])==len(D[2]);print('tranches sans compte',int(np.asarray(x['abs']).sum()));return D,np.asarray(x['n'],float),np.asarray(x['nb'],float)
if __name__=='__main__':
    d,mode=sys.argv[1:3]
    if mode=='prepare':
        import duckdb;c=duckdb.connect();c.execute(f"set memory_limit='10GB';set temp_directory='{d}/d/tmp'")
        c.execute(f"copy (select pid,s,sum(n) n,sum(nb) nb from '{d}/n/*.parquet' group by all order by 1,2) to '{d}/n.parquet' (format parquet)");sys.exit()
    import lightgbm as lgb
    D,n,na=charge(d);deb,fin,s,c,v=D;hi=Z.FEN['verification'][0];J=5760
    T=np.array(situations(deb,fin,s,c,v,n,na,hi-244));t=T[:,13];a=T[t<hi-3*J-250];w=T[t>=hi-3*J]
    m=lgb.train(dict(objective='regression',learning_rate=.03,num_leaves=31,min_data_in_leaf=500,feature_fraction=.6,bagging_fraction=.7,bagging_freq=1,lambda_l2=10,max_bin=127,num_threads=4,seed=7,verbose=-1),lgb.Dataset(a[:,:11].astype('float32'),np.minimum(a[:,11],1),feature_name=X),300)
    pv=m.predict(w[:,:11].astype('float32'));q=np.quantile(pv,.25);m.save_model(f'{d}/filtre.txt');exporte(m,q,w,pv,d);print(len(a),'situations apprises',len(w),'pour le seuil',q)
    for k,z in (('refusées',pv<q),('gardées',pv>=q)): print('réglage',k,int(z.sum()),'perd >50 % en 1 h',round(100*(w[z,12]<-.5).mean(),1),'net',round(100*w[z,11].mean(),1))
    lo,hi=Z.FEN['verification'];A=np.array(sorted(x for x in Y.signaux(*D,Z.j(1786320000+43200),0,*Y.AGE['jeune'],400,0) if lo<=x[0]<hi),np.int64)
    cv={};F=[]
    for tt,p in A:
        if p not in cv: cv[p]=(s[deb[p]:fin[p]],c[deb[p]:fin[p]],cumul(v[deb[p]:fin[p]]),cumul(n[deb[p]:fin[p]]),cumul(na[deb[p]:fin[p]]))
        F.append(mesures(*cv[p],tt))
    g=m.predict(np.array(F).astype('float32'))>=q;print('signaux',len(A),'gardés',int(g.sum()))
    for nom,B in (('sans filtre',A),('avec filtre',A[g])):
        R=E.une(D,B,lo,hi,1,4,6000);print('ÉTAPE 1',nom,{k:float(x) for k,x in Z.resume(R).items()})
        for u in range(lo,hi,3*J):
            z=R[(R[:,1]>=u)&(R[:,1]<u+3*J)]
            if len(z): print('   départs jour',(u-lo)//J+1,len(z),float(Z.resume(z)['reussies']))
        R=Z.tentatives(*D[:4],B[:,0],B[:,1],lo,hi,1,1.,6000,7);print('AGRESSIF',nom,{k:float(x) for k,x in Z.resume(R).items()})
