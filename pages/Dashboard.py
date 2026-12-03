import streamlit as st
import pandas as pd
import plotly.express as px
import traceback
from utils import auth
from services.dashboard import resumo, vendas_por_mes, produtos_mais_vendidos

st.set_page_config(page_title="Dashboard | Distribuidora ERP", layout="wide")

auth.exibir_autenticacao()
    
st.title("Dashboard gerencial")
st.caption("Indicadores calculados a partir dos registros persistidos no ERP.")
try:
    r = resumo()
    c = st.columns(3)
    c[0].metric("Vendas no mês", f"R$ {r['vendas_mes']:,.2f}".replace(',', 'X').replace('.', ',').replace('X','.'))
    c[1].metric("Vendas no mês (qtd.)", r['quantidade_vendas_mes'])
    c[2].metric("Compras no mês", f"R$ {r['compras_mes']:,.2f}".replace(',', 'X').replace('.', ',').replace('X','.'))
    c = st.columns(3)
    c[0].metric("Contas a receber", f"R$ {r['a_receber']:,.2f}".replace(',', 'X').replace('.', ',').replace('X','.'))
    c[1].metric("Contas a pagar", f"R$ {r['a_pagar']:,.2f}".replace(',', 'X').replace('.', ',').replace('X','.'))
    c[2].metric("Produtos com estoque baixo", r['produtos_estoque_baixo'])
    mensal = pd.DataFrame(vendas_por_mes())
    if not mensal.empty:
        mensal['total'] = pd.to_numeric(mensal['total'])
        st.subheader("Faturamento mensal")
        st.plotly_chart(px.line(mensal, x='mes', y='total', markers=True, labels={'mes':'Mês','total':'Vendas (R$)'}), width='stretch')
    mais = pd.DataFrame(produtos_mais_vendidos())
    if not mais.empty:
        st.subheader("Produtos mais vendidos")
        st.plotly_chart(px.bar(mais, x='nome', y='quantidade', labels={'nome':'Produto','quantidade':'Quantidade vendida'}), width='stretch')
except Exception as e:
    st.error(f"Não foi possível carregar o dashboard. Verifique conexão e schema do banco. Detalhe: {e}")
    st.code(traceback.format_exc())
