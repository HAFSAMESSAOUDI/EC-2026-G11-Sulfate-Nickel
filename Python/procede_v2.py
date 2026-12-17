"""Bilan horaire des scénarios G11, sans lecture des sorties du simulateur."""
import numpy as np

NOMS = ["Water","NiSO4","MgSO4","ZnSO4","CuSO4","CaSO4","K2SO4","Na2SO4","Hydrate"]
TRACES = ["Mg","Zn","Cu","Ca","K","Na"]
LIMITES = np.array([10,3,1,10,10,50])
M = np.array([18.01528,154.75,120.37,161.44,159.61,136.14,174.26,142.04,262.84168])
METAL = np.array([58.6934,24.305,65.38,63.546,40.078,78.1966,45.97954])
TITRES = np.array([70.11,.87,.55,.21,.02,.01,.007])
A = np.array([1.26,1.06,.11,.07,.09,.001])
B = np.array([.22,.19,.08,.06,.03,.0005])
D = np.array([.19,.15,.04,.08,.01,.00025])
K = A/TITRES[1:]*.07011/.9
ENTREES = "F01 Sa2 Sa3 W11 W12 W13".split()
SORTIES = "PR01 RJ01 D01 H01 H02 H03".split()

def solution(m, sel=0):
    v = np.zeros(9)
    v[0], v[1] = m-sel, sel
    return v

def nickel(v):
    return METAL[0]*(v[1]/M[1]+v[8]/M[8])

def ppm(v):
    return v[2:8]*METAL[1:]/M[2:8]*1e6/v.sum()

def equivalent(v):
    t = v.copy()
    t[:2] += t[8]*np.array([6*M[0],M[1]])/M[8]
    t[8] = 0
    return t

def simuler(retour=25, retrait=99.5, evaporation=60., charge=133.4/.07011):
    if not (0 <= retour <= 50 and 0 <= retrait <= 100 and 0 < evaporation < 100 and charge > 0):
        raise ValueError("Paramètres hors domaine.")
    sels = TITRES*M[1:8]/METAL
    f = np.r_[1000-sels.sum(),sels,0.]*charge/1000
    epure = f.copy()
    epure[:2] *= .999
    epure[2:8] *= 1-retrait/100
    u = dict(F01=f,A01=epure,J01=f-epure,F02=epure)
    r = solution(0)
    for it in range(200):
        melange = epure+r
        vapeur = solution(melange[0]*evaporation/100)
        m = melange-vapeur
        ni = nickel(m)
        q = K*m[2:8]/ni
        c = (ni-.13413*m.sum())/(METAL[0]/M[8]-.13413*(1+q.sum()))
        if c <= 0:
            raise ValueError("Pas de cristaux dans ce domaine. Augmentez l’évaporation.")
        cristal = solution(c,c*M[1]/M[8])
        cristal[2:8] = q*c
        l = m-cristal
        if l.min() < -1e-9:
            raise ValueError("Le partage imposé dépasse la masse disponible. Réduisez l’évaporation.")
        nouveau = l*retour/100
        if np.max(abs(nouveau-r)) < 1e-10:
            break
        r = nouveau
    else:
        raise ValueError("Boucle de recyclage non convergée.")
    u.update(W01=vapeur,V01=vapeur,D01=vapeur,M01=m,C01=cristal,L01=l,
             P01=l-nouveau,R01=nouveau,R02=r)
    etapes = [(1,np.full(6,.9)),(179.9/208.4,B/A*179.9/208.4),
              (148.3/179.9,np.minimum(.99,D/B*148.3/179.9))]
    for j,(ratio,part) in enumerate(etapes,1):
        pulpe = cristal.copy()
        if j > 1:
            sat = c*.85/.15
            u[f"Sa{j}"] = solution(sat,sat*.14465*M[1]/METAL[0])
            pulpe += u[f"Sa{j}"]
            u[f"B0{j}"] = pulpe.copy()
        c *= ratio
        cristal = solution(c,c*M[1]/M[8])
        cristal[2:8] = pulpe[2:8]*part
        humide = cristal.sum()/.95
        eau = solution(.1*humide)
        gateau = cristal+solution(.05*humide)
        u[f"W1{j}"],u[f"S0{j}"] = eau,pulpe+eau
        u[f"G0{j}"],u[f"L1{j}"] = gateau,pulpe+eau-gateau
        u[f"H0{j}"],u[f"C1{j}"] = gateau-cristal,cristal
    produit = cristal.copy()
    produit[8] = produit[:2].sum()
    produit[:2] = 0
    u["PR01"] = produit
    u["RJ01"] = sum(u[k] for k in ("J01","P01","L11","L12","L13"))
    entree = sum(u[k] for k in ENTREES)
    sortie = sum(equivalent(u[k]) for k in SORTIES)
    erreur = max(abs(entree-sortie))
    if erreur > 1e-6 or min(v.min() for v in u.values()) < -1e-7:
        raise ValueError("Bilan incohérent. Vérifiez les paramètres.")
    return u, {"Produit (g/h)":produit.sum(),"Hydrate (%)":100*produit[8]/produit.sum(),
               "Ni récupéré (%)":100*nickel(produit)/nickel(entree),
               "Rejets (g/h)":u["RJ01"].sum(),"Ni entrant (g/h)":nickel(entree),
               "Ni produit (g/h)":nickel(produit),"Ni rejeté (g/h)":nickel(u["RJ01"]),
               "Résidu (g/h)":erreur,"Itérations":it+1}
