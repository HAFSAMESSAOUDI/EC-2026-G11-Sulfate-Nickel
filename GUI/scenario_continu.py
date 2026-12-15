import streamlit as st
import pandas as pd
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"Python"))
from recyclage import Input,simulate
st.set_page_config(page_title='NiSO₄ · 6H₂O',layout='wide')
st.title('Recyclage des eaux mères à 50 °C')
st.caption('AMMAR Olaya · ABAACH Maroua | FST Settat')
st.info('Scénario continu exploratoire en kg/h. Le cas de référence DWSIM est exprimé en g par lot. Les facteurs Mg sont indicatifs et ne certifient pas la qualité batterie.')
with st.sidebar:
    f=st.number_input('Alimentation (kg/h)',min_value=1.,value=10000.)
    n=st.number_input('Ni alimentation (g/kg)',min_value=1.,max_value=130.,value=70.11)
    e=st.slider('Eau évaporée (%)',0,80,60)
    r=st.slider('Recyclage eaux mères (%)',0,95,0)
    k=st.selectbox('Étapes de repulping (Mg)',[0,1,2],index=2)
p=Input(feed=f,ni_gkg=n,evaporation=e/100,recycle=r/100,repulp=k)
a=simulate(p)
for col,(label,value) in zip(st.columns(4),[("Cristaux (kg/h)",a['crystals_kg_h']),("Rendement Ni (%)",a['recovery_pct']),("Vapeur (kg/h)",a['vapor_kg_h']),("Chaleur estimée (kW)",a['energy_kW'])]): col.metric(label,f'{value:,.2f}')
st.subheader('Bilan matière');st.json({k:v for k,v in a.items() if k!='impurities'})
st.subheader('Impuretés — estimation');st.dataframe(pd.DataFrame(a['impurities']),hide_index=True)
st.subheader('Sensibilité à l’évaporation'); rows=[]
for e in range(0,81,5):
    x=simulate(replace(p,evaporation=e/100));rows.append({'Evaporation (%)':e,'Cristaux (kg/h)':x['crystals_kg_h'],'Vapeur (kg/h)':x['vapor_kg_h']})
df=pd.DataFrame(rows).set_index('Evaporation (%)');st.line_chart(df);st.download_button('Exporter CSV',df.to_csv(),'sensibilite.csv')
