"""French tag parsing and low-minus-high bootstrap from the density analysis."""
import re
import numpy as np
import pandas as pd
def parse_ud(content):
    for block in content.strip().split('\n\n'):
        lines=block.splitlines()
        words=[line.split('\t')[9] for line in lines if re.match(r'^\d+\t',line)]
        if not words: continue
        text=next(l for l in lines if l.startswith('# text =')).split('=',1)[1].strip()
        tags=[token.split('|') for token in words]
        yield (text,len(tags),sum('LangO=fr' in t for t in tags),sum('lango=fr' in t for t in tags),
               sum(any(k.startswith('lango=') for k in t) for t in tags))
def key(t):
    return re.sub(r'(.)\1{2,}',r'\1\1',re.sub(r'[\W_]+','',str(t).lower()))
def density_bins(x):
    a=np.asarray(x,dtype=float)
    assert np.isfinite(a).all() and a.min()>=0 and a.max()<=1
    return np.searchsorted([0,.25,.5],a,side='left')
lat = re.compile(r'[A-Za-zÀ-ɏ]')
def frac(t):
    w=str(t).split()
    return np.mean([bool(lat.search(x)) for x in w]) if w else 0.
def paired_gap(A,Z,rng,B=10000,chunk=128):
    # Each input has shape [conditions, seeds, items]. Each replicate draws S seeds
    # once for both bins, then a separate sample of items in each bin shared across seeds.
    # Integer numerators retain exact zero ties even with unequal bin sizes.
    M,S,na=A.shape
    nz=Z.shape[2]
    assert A.shape[:2]==Z.shape[:2] and min(na,nz)>0
    dist=np.zeros((M,B),dtype=np.float64)
    for j in range(0,B,chunk):
        n=min(chunk,B-j)
        ss=rng.integers(0,S,size=(n,S))
        sw=np.eye(S,dtype=np.int64)[ss].sum(axis=1)
        def totals(x):
            N=x.shape[-1]
            inds=rng.integers(0,N,size=(n,N))
            wt=np.bincount((inds+np.arange(n)[:,None]*N).ravel(),minlength=n*N).reshape(n,N)
            sums=(x.reshape(M*S,N)@wt.T).reshape(M,S,n)
            return (sums*sw.T[None,:,:]).sum(axis=1)
        dist[:,j:j+n]=(totals(A)*nz-totals(Z)*na)/(S*na*nz)
    return dist
def holm(p):
    idx=np.argsort(p)
    ordered=np.maximum.accumulate(np.asarray(p)[idx]*np.arange(len(p),0,-1))
    return np.minimum(ordered[np.argsort(idx)],1.)

def original_draws(x,B=10000):
    # Same interleaved seed and item draws as Notebook 11. All models see the same draws.
    g=np.random.default_rng(42)
    M,S,n=x.shape
    draws=np.empty((M,B))
    for j in range(B):
        ss=g.integers(0,S,S)
        ii=g.integers(0,n,n)
        draws[:,j]=x[:,ss,:][:,:,ii].mean(axis=(1,2))
    return draws
def p1(d):
    m=min(int((d<=0).sum()),int((d>=0).sum()))
    return min(1.,2*(1+m)/(len(d)+1))
def evaluate(assignment, correct, B=10000, rs=42):
    """Use ordered datasets and conditions so the seed streams match the saved run."""
    models = ['C0r','C4','C5','S0-dz','S2-dz','F']
    correct = {k: np.asarray(correct[k]) for k in ('narabizi','myc_mixed')}
    for k,x in correct.items():
        if (x.shape != (6,5,len(assignment[k])) or not np.isin(x,[0,1]).all()
                or set(assignment[k]) != set(range(4))):
            raise ValueError('Check the bin assignments and correctness array for ' + k)
        correct[k] = x.astype(np.int64)
    assignment = {k: np.asarray(assignment[k]) for k in correct}
    rows=[]; means=[]
    for (ds,X),stream in zip(correct.items(),np.random.SeedSequence(rs).spawn(len(correct))):
        idx=assignment[ds]; parts=[X[:,:,idx==j] for j in range(4)]
        low,high=parts[0],parts[-1]
        paired=paired_gap(low,high,np.random.default_rng(stream),B)
        separate=[original_draws(part,B) for part in parts]
        for i,c in enumerate(models):
            for j,part in enumerate(parts):
                lo,hi=np.percentile(separate[j][i],[2.5,97.5])
                means.append(dict(dataset=ds,condition=c,bin_index=j,n=part.shape[2],recall=part[i].mean(),ci_low=lo,ci_high=hi))
            for method,d in [('original',separate[0][i]-separate[-1][i]),('paired',paired[i])]:
                l,h=np.percentile(d,[2.5,97.5])
                rows.append(dict(dataset=ds,condition=c,method=method,n_low=low.shape[2],n_high=high.shape[2],
                     low_recall=low[i].mean(),high_recall=high[i].mean(),gap=low[i].mean()-high[i].mean(),
                     ci_low=l,ci_high=h,p_add1=p1(d),n_le0=int((d<=0).sum()),n_ge0=int((d>=0).sum())))
    df=pd.DataFrame(rows)
    for method in ('original','paired'):
        ix=df.method==method
        assert ix.sum()==12
        df.loc[ix,'holm']=holm(df.loc[ix,'p_add1'].to_numpy())
    df['significant']=df.holm<.05
    return df,pd.DataFrame(means)
