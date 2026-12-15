from pathlib import Path
import sys
import tkinter as tk
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"Python"))
from modele import energie

def calcul():
    try:
        v,q,n = energie(*(float(x.get().replace(",",".")) for x in champs))
        message.set(f"Eau évaporée     {v:.1f} g\nChaleur brute     {q:.1f} kJ\nApport externe   {n:.1f} kJ\nÉconomie            {q-n:.1f} kJ")
    except ValueError:
        message.set("Valeurs incorrectes.\nÉvaporation de 50 à 65 %.\nRécupération de 0 à 30 %.")

if __name__ == "__main__":
    app=tk.Tk()
    app.title("G11 | Évaporation")
    app.configure(bg="#103447",padx=26,pady=22)
    def label(t,sz,c):
        tk.Label(app,text=t,font=("Segoe UI",sz),fg=c,bg="#103447").pack(anchor="w")
    label("GROUPE 11     /     NiSO₄ · 6H₂O",10,"#8de3cc")
    label("Bilan thermique par lot",19,"white")
    champs=[]
    for titre,val in [("Eau évaporée (%)   •   50 à 65","60"),("Chaleur latente récupérée (%)   •   0 à 30","20")]:
        label(titre,11,"#dceef2")
        x=tk.Entry(app,font=("Segoe UI",13),relief="flat")
        x.insert(0,val)
        x.pack(fill="x",pady=6)
        champs.append(x)
    tk.Button(app,text="Calculer",command=calcul,relief="flat",bg="#80e2c5",font=("Segoe UI",12,"bold")).pack(fill="x",pady=8)
    message=tk.StringVar()
    tk.Label(app,textvariable=message,justify="left",bg="#103447",fg="white",font=("Segoe UI",14)).pack(anchor="w")
    label("Estimation thermique • énergie auxiliaire exclue",10,"#8de3cc")
    app.bind("<Return>",lambda event:calcul())
    calcul()
    app.mainloop()
