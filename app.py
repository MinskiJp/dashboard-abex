import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Mercado Tech — SO 2025", layout="wide", page_icon="📊")
NAVY="#2B3A67"; RED="#C0392B"

@st.cache_data
def load():
    return pd.read_csv("Base_Final_dashboard.csv")
df = load()

st.markdown(f"<h1 style='color:{NAVY};margin-bottom:0'>Mercado de tecnologia — Stack Overflow 2025</h1>"
            "<p style='color:#666;margin-top:4px'>Salário, adoção de IA e perfis de carreira dos desenvolvedores</p>",
            unsafe_allow_html=True)

# ---------- filtros ----------
st.sidebar.header("Filtros")
paises = ["(todos)"] + sorted(df["pais"].dropna().unique().tolist())
sel_pais = st.sidebar.selectbox("País", paises)
sel_exp = st.sidebar.multiselect("Faixa de experiência", ["0-2","3-5","6-10","11-20","21+"],
                                 default=["0-2","3-5","6-10","11-20","21+"])
sel_persona = st.sidebar.multiselect("Perfil (cluster)", sorted(df["persona"].unique()),
                                     default=sorted(df["persona"].unique()))
f = df.copy()
if sel_pais!="(todos)": f=f[f["pais"]==sel_pais]
if sel_exp: f=f[f["faixa_exp"].isin(sel_exp)]
if sel_persona: f=f[f["persona"].isin(sel_persona)]

# ---------- KPIs ----------
c1,c2,c3,c4 = st.columns(4)
c1.metric("Salário mediano (US$/ano)", f"{f['salario_usd'].median():,.0f}".replace(",","."))
c2.metric("Adoção de IA", f"{f['usa_ia'].mean()*100:.1f}%")
c3.metric("Experiência mediana", f"{f['exp_anos'].median():.0f} anos")
arch=f[f['is_architect']==1]['salario_usd'].median(); out=f[f['is_architect']==0]['salario_usd'].median()
premio = (arch/out-1)*100 if out and not pd.isna(arch) else 0
c4.metric("Prêmio do arquiteto", f"+{premio:.0f}%")
c1b,_=st.columns([1,3]); c1b.metric("Nº de respondentes", f"{len(f):,}".replace(",","."))
st.divider()

tab1,tab2,tab3 = st.tabs(["Visão geral","Perfis de carreira","Cargos e países"])

FAIXAS=["0-2","3-5","6-10","11-20","21+"]
def bar(data, xcol, ycol, titulo, color=NAVY, xsort=None):
    ch=(alt.Chart(data).mark_bar(color=color, cornerRadiusEnd=3)
        .encode(x=alt.X(f"{xcol}:N", sort=xsort, title=None),
                y=alt.Y(f"{ycol}:Q", title=None),
                tooltip=list(data.columns))
        .properties(height=300, title=titulo))
    st.altair_chart(ch, use_container_width=True)

with tab1:
    colA,colB = st.columns(2)
    with colA:
        g=f.groupby("faixa_exp",as_index=False)["salario_usd"].median()
        bar(g,"faixa_exp","salario_usd","Salário mediano por experiência",xsort=FAIXAS)
    with colB:
        g2=f.groupby("faixa_exp",as_index=False)["usa_ia"].mean(); g2["usa_ia"]=(g2["usa_ia"]*100).round(1)
        bar(g2,"faixa_exp","usa_ia","Adoção de IA (%) por experiência",color=RED,xsort=FAIXAS)
    st.caption("Leitura: o salário cresce com a experiência, mas a adoção de IA cai nas faixas mais sêniores.")

with tab2:
    colA,colB=st.columns(2)
    with colA:
        g=f.groupby("persona",as_index=False)["salario_usd"].median().sort_values("salario_usd")
        bar(g,"persona","salario_usd","Salário mediano por perfil (cluster)",xsort="-y")
    with colB:
        g2=f.groupby("persona",as_index=False)["usa_ia"].mean(); g2["usa_ia"]=(g2["usa_ia"]*100).round(1)
        bar(g2,"persona","usa_ia","Adoção de IA (%) por perfil",color=RED,xsort="-y")
    st.caption("Quatro perfis de carreira identificados por K-Means. O grupo mais sênior é o que menos usa IA.")

with tab3:
    colA,colB=st.columns(2)
    with colA:
        top=f["cargo"].value_counts().head(10).index
        g=f[f["cargo"].isin(top)].groupby("cargo",as_index=False)["salario_usd"].median().sort_values("salario_usd")
        g["cargo"]=g["cargo"].str.slice(0,26)
        bar(g,"cargo","salario_usd","Salário mediano por cargo (top 10)",xsort="-y")
    with colB:
        topc=f["pais"].value_counts().head(10).index
        g2=f[f["pais"].isin(topc)].groupby("pais",as_index=False)["salario_usd"].median().sort_values("salario_usd")
        bar(g2,"pais","salario_usd","Salário mediano por país (top 10)",xsort="-y")
    st.caption("Comparação de salário mediano por cargo e por país (apenas categorias com amostra relevante).")
