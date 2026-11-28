import streamlit as st
import pandas as pd
from utils import auth
from repositories import financeiro_repository
from services import financeiro_service
from enums.tipo_conta_financeira import TipoContaFinanceira
from enums.tipo_movimentacao_financeira import TipoMovimentacaoFinanceira
from enums.status_conta_financeira import StatusDaContaFinanceira
from enums.forma_pagamento import FormaPagamento
from enums.origem_conta_financeira import OrigemContaFinanceira
from enums.forma_pagamento import FormaPagamento
from utils import mensagens

st.set_page_config(page_title="Financeiro | Distribuidora ERP", layout="wide")

auth.exibir_tela_login()

usuario=auth.get_usuario()
st.title("Financeiro")

mensagens.exibir_mensagem("formulario")

pagar,receber=st.tabs(["Contas a pagar","Contas a receber"])

pagar.subheader("Pagamento")
receber.subheader("Recebimento")

for tab,tipo,label in [(pagar,TipoContaFinanceira.PAGAR.name,TipoMovimentacaoFinanceira.PAGAMENTO.name),
                           (receber,TipoContaFinanceira.RECEBER.name, TipoMovimentacaoFinanceira.RECEBIMENTO.name)]:
    try:
        with tab:
            contas=[x for x in financeiro_repository.listar_contas(tipo) if x['status'] in (StatusDaContaFinanceira.ABERTA.name, 
                                                                StatusDaContaFinanceira.PARCIAL.name)]
            
            if contas:
                with st.form(f"liquidar_{tipo}"):
                    
                    conta=st.selectbox("Conta", contas, format_func=lambda x:f"#{x['id']} · {x['descricao']} · saldo R$ {x['saldo']} · vence {x['vencimento']}")
                    valor=st.number_input(f"Valor do {label.lower()} (R$)", min_value=0.01, max_value=float(conta['saldo']), value=float(conta['saldo']), step=1.0)
                    forma=st.selectbox("Forma", [forma.name for forma in FormaPagamento])
                    obs=st.text_input("Observação")
                    if st.form_submit_button(f"Registrar {label.lower()}"):
                        try:
                            financeiro_service.registrar_movimentacao_financeira(conta['id'],valor,forma,usuario.get('email'),obs)
                            mensagens.definir_mensagem("sucesso", "formulario", f"{label} registrado.")

                        except Exception as e: 
                            mensagens.definir_mensagem("erro", "formulario", str(e))
                        
                        st.rerun()
                            
            else:
                st.text("Não há contas abertas ou parciais neste grupo.")
                
    except Exception as e:
        mensagens.definir_mensagem("erro", "formulario", "Não foi possível concluir a ação: "+str(e)) 

mensagens.exibir_mensagem("tabela_contas")           
try:        
    st.subheader("Todas as contas")
    df_contas = pd.DataFrame(financeiro_repository.listar_contas(tipo))
    df_contas["tipo"] = df_contas["tipo"].map(lambda x: TipoContaFinanceira[x].value)
    df_contas["origem"] = df_contas["origem"].map(lambda x: OrigemContaFinanceira[x].value)
    df_contas["status"] = df_contas["status"].map(lambda x: StatusDaContaFinanceira[x].value)
    df_contas["criado_em"] = df_contas["criado_em"].map(lambda x: x.strftime("%d/%m/%Y - %H:%M:%S"))
    st.dataframe(df_contas, width='stretch', hide_index=True)
except Exception as e:
    mensagens.definir_mensagem("cuidado", "tabela_contas", "Não foi possível carregar contas: "+str(e))

    
mensagens.exibir_mensagem("tabela_financeiro")
try:  
    st.subheader("Histórico financeiro")
    df_historico = pd.DataFrame(financeiro_repository.listar_movimentacoes())
    df_historico["tipo"] = df_historico["tipo"].map(lambda x: TipoMovimentacaoFinanceira[x].value)
    df_historico["conta_tipo"] = df_historico["conta_tipo"].map(lambda x: TipoContaFinanceira[x].value)
    df_historico["forma"] = df_historico["forma"].map(lambda x: FormaPagamento[x].value)
    df_historico["ocorrido_em"] = df_historico["ocorrido_em"].map(lambda x: x.strftime("%d/%m/%Y - %H:%M:%S"))
    st.dataframe(df_historico, width='stretch', hide_index=True)
except Exception as e: 
    mensagens.definir_mensagem("cuidado", "tabela_financeiro", "Não foi possível carregar histórico financeiro: "+str(e))
