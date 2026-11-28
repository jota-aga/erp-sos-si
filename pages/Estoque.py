import streamlit as st
import pandas as pd
from enum import Enum
from utils import auth, mensagens
from repositories.operacoes import listar_saldos, listar_movimentacoes_estoque
from enums.tipo_movimentacao_estoque import TipoMovimentacaoNoEstoque
from enums.tipo_unidade import TipoUnidade

st.set_page_config(page_title="Estoque | Distribuidora ERP", layout="wide")

auth.exibir_tela_login()

st.title("Estoque")

mensagens.exibir_mensagem("pagina")

try:    
    saldos=pd.DataFrame(listar_saldos())
    saldos["unidade"] = saldos["unidade"].map(lambda x: TipoUnidade[x].value)
    if not saldos.empty:
        baixos=saldos[saldos['estoque_baixo']==True]
        if not baixos.empty: 
            mensagens.definir_mensagem("cuidado", "tabela", f"{len(baixos)} produto(s) no estoque mínimo ou abaixo dele.")
            mensagens.exibir_mensagem("tabela")
            
    st.subheader("Saldo atual")
    st.dataframe(saldos, width="stretch", hide_index=True)
    st.subheader("Histórico de movimentações")

    df = pd.DataFrame(listar_movimentacoes_estoque())

    df["tipo"] = df["tipo"].map(lambda x: TipoMovimentacaoNoEstoque[x].value)
    df["ocorrido_em"] = df["ocorrido_em"].map(lambda x: x.strftime("%d/%m/%Y - %H:%M:%S"))


    st.dataframe(df, width="stretch", hide_index=True)
    
except Exception as e: 
    mensagens.definir_mensagem("erro", "pagina", str(e))
