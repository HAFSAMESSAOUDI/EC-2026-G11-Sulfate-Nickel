from dataclasses import dataclass

A=154.75/262.84
W=1-A
NI=58.69/262.84
FEED={'Ca':20,'K':10,'Na':7,'Cu':210,'Mg':870,'Zn':550}
# Apparent partition ratios from Choi table 2/3 (60% evaporation), not universal equilibrium constants.
K={'Ca':.05/.03,'K':.01/.04,'Na':0,'Cu':.16/.31,'Mg':1.52/1.76,'Zn':1.26/1.33}
LIMITS={'Mg':20,'Ca':20,'Co':20,'Fe':10,'Mn':10}
@dataclass
class Input:
    feed:float=10000
    ni_gkg:float=70.11
    evaporation:float=.60
    mother_ni_gkg:float=134.13
    temperature:float=50
    recycle:float=0
    repulp:int=2
    cp:float=3.5
    latent:float=2383
    inlet_temperature:float=25

def simulate(p=Input(), impurities=None):
    if not (p.feed>0 and 0<p.ni_gkg<p.mother_ni_gkg<NI*1000 and 0<=p.evaporation<1 and 0<=p.recycle<1 and p.repulp in (0,1,2) and p.temperature==50):
        raise ValueError('Entrées invalides; modèle calibré uniquement à 50 °C.')
    n=p.feed*p.ni_gkg/1000*154.75/58.69
    water=p.feed-n
    s=p.mother_ni_gkg/1000*154.75/58.69
    # trace elements excluded from bulk binary balance
    def pass_(n,w):
        v=w*p.evaporation
        c=max(0,(n-s*(n+w-v))/(A-s))
        c=min(c,n/A,(w-v)/W)
        return v,c,n-A*c,w-v-W*c
    nf,wf=n,water
    for i in range(10000):
        v,c,nl,wl=pass_(nf,wf)
        nn,ww=n+p.recycle*nl,water+p.recycle*wl
        if max(abs(nn-nf),abs(ww-wf))<1e-8: break
        nf,wf=nn,ww
    else: raise RuntimeError('Recyclage non convergé')
    l=nl+wl; purge=l*(1-p.recycle)
    rows=[]
    for el,ppm in (FEED if impurities is None else impurities).items():
        if ppm<0: raise ValueError('Impureté négative')
        if el not in K: continue
        incoming=p.feed*ppm/1e6
        den=K[el]*c+(1-p.recycle)*l
        liquid=incoming/den if den else 0
        raw=K[el]*liquid*c
        final=raw*((.23 if p.repulp>=1 else 1)*(.74 if p.repulp>=2 else 1) if el=='Mg' else 1)
        rows.append(dict(element=el,feed_kg_h=incoming,raw_ppm=raw/c*1e6 if c else None,final_ppm=final/c*1e6 if c else None,purge_kg_h=liquid*purge,wash_reject_kg_h=raw-final,limit_ppm=LIMITS.get(el)))
    q=(p.feed*p.cp*(p.temperature-p.inlet_temperature)+v*p.latent)/3600
    return dict(feed_kg_h=p.feed,crystals_kg_h=c,vapor_kg_h=v,mother_kg_h=l,recycle_kg_h=l*p.recycle,purge_kg_h=purge,mother_Ni_gkg=nl/l*58.69/154.75*1000 if l else 0,recovery_pct=100*c*NI/(p.feed*p.ni_gkg/1000),mass_error_kg_h=p.feed-v-c-purge,energy_kW=q,impurities=rows,quality='Non certifiable : éléments non mesurés et modèle simplifié')
