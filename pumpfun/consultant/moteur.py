PALIERS=[(98240,.003),(49120,.0055),(19650,.0085),(9820,.0095),(4420,.01),(2460,.011),(1470,.0115),(420,.012),(0,.0125)]
SOL=60.0;SERV=.005;GLIS=.01;RES=.0005
def fp(px): return next(f for s,f in PALIERS if px*1e9>=s)
def liq(px): return (16.4*px*1e9)**.5
def minutes(C):
    """prix minute par minute de 0 à 245 : (haut, bas, clôture), trous remplis par la dernière clôture"""
    av=[x for x in C['b'] if x[0]<0];c=av[-1][4] if av else C['h'][-1][4];d={x[0]:x for x in C['b'] if x[0]>=0};r=[]
    for i in range(246):
        if i in d: x=d[i];c=x[4];r.append((max(x[2],c),min(x[3],c),c))
        else: r.append((c,c,c))
    return r
def trade(C,mise,stop,obj,duree,suiv=None,M=None):
    """mise en euros, stop/obj/suiv en fractions positives ; rend (euros rendus, motif, minute, variation brute)"""
    M=M or minutes(C);s=mise/SOL;p=M[0][2];net=(s-RES)/(1+fp(p)+SERV);k=net/(p*(1+net/liq(p))*(1+GLIS));haut=p
    for i in range(1,int(duree)+1):
        h,l,c=M[i];n=p*(1-stop);m='stop'
        if suiv and haut*(1-suiv)>n: n=haut*(1-suiv);m='suiveur'
        if l<=n: x=min(n,c);break
        if obj and h>=p*(1+obj): x=p*(1+obj);m='objectif';break
        haut=max(haut,h)
    else: x=c;m='durée'
    b=k*x;b=b/(1+b/liq(x))*(1-GLIS);return max(0,b*(1-fp(x)-SERV)-RES)*SOL,m,i,x/p-1
