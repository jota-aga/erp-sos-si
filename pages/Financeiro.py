import streamlit as st
import pandas as pd
from utils import auth
from services import financeiro_service, conta_financeira_service
from enums.tipo_conta_financeira import TipoContaFinanceira
from enums.tipo_movimentacao_financeira import TipoMovimentacaoFinanceira
from enums.status_conta_financeira import StatusDaContaFinanceira
from enums.forma_pagamento import FormaPagamento
from enums.origem_conta_financeira import OrigemContaFinanceira
from enums.forma_pagamento import FormaPagamento
from enums.modo_formulario import ModoFormulario
from utils import mensagens
from datetime import date, timedelta
from entities.conta_financeira import ContaFinanceira

conta = None
tipos_conta = [TipoContaFinanceira.PAGAR.name, TipoContaFinanceira.RECEBER.name]

def iniciar_nova_conta_manual():
    conta = ContaFinanceira()
    conta.tipo_conta = TipoContaFinanceira.PAGAR.name
    conta.descricao = ""
    conta.vencimento = date.today() + timedelta(days=30)
    conta.valor_original = 1
    conta.valor_pago = 0
    conta.contraparte = ""
    
    return conta

st.set_page_config(page_title="Financeiro | Distribuidora ERP", layout="wide")

auth.exibir_autenticacao()

usuario=auth.get_usuario()
st.title("Financeiro")

mensagens.exibir_mensagem("formulario_conta")

with st.expander("Cadastrar conta manual", expanded=False):
    st.subheader("Formulário Conta Manual")
    conta = iniciar_nova_conta_manual()
    with st.form("conta_manual"):
        conta.tipo_conta = st.selectbox("Tipo de Conta", tipos_conta, index= tipos_conta.index(conta.tipo_conta))
        conta.descricao = st.text_input("Descrição", value=conta.descricao)
        conta.vencimento = st.date_input("Vencimento da conta a pagar",  value=conta.vencimento)
        conta.valor_original = st.number_input("Valor a ser pago", 1, value=conta.valor_original)
        conta.valor_pago = st.number_input("Valor já pago", 0, value=conta.valor_pago)
        conta.contraparte = st.text_input("Contraparte", value=conta.contraparte)
        if st.form_submit_button(ModoFormulario.CADASTRAR.value+" Conta"):
            try:
                financeiro_service.registrar_conta_manual(conta)
                mensagens.definir_mensagem("sucesso", "formulario_conta", "Conta Registrada")
                        
            except Exception as e:
                mensagens.definir_mensagem("erro", "formulario_conta", str(e))
                                                
            st.rerun()


mensagens.exibir_mensagem("formulario_financeiro")
pagar,receber=st.tabs(["Contas a pagar","Contas a receber"])

pagar.subheader("Formulário Pagamento")
receber.subheader("Formulário Recebimento")

for tab,tipo,label in [(pagar,TipoContaFinanceira.PAGAR.name,TipoMovimentacaoFinanceira.PAGAMENTO.value),
                           (receber,TipoContaFinanceira.RECEBER.name, TipoMovimentacaoFinanceira.RECEBIMENTO.value)]:
    try:
        with tab:            
            contas=[x for x in conta_financeira_service.listar_contas_por_tipo(tipo) if x['status'] in (StatusDaContaFinanceira.ABERTA.name, 
                                                                StatusDaContaFinanceira.PARCIAL.name)]
            if contas:
                with st.form(f"liquidar_{tipo}"):
                    
                    conta=st.selectbox("Conta", contas, format_func=lambda x:f"#{x['id']} · {x['descricao']} · saldo R$ {x['saldo']} · vence {x['vencimento']}")
                    valor=st.number_input(f"Valor do {label.lower()} (R$)", min_value=0.01, max_value=float(conta['saldo']), value=float(conta['saldo']), step=1.0)
                    forma=st.selectbox("Forma", [forma.name for forma in FormaPagamento])
                    obs=st.text_input("Observação")
                    if st.form_submit_button(f"{ModoFormulario.CADASTRAR.value} {label}"):
                        try:
                            financeiro_service.registrar_movimentacao_financeira(conta['id'],valor,forma,usuario.get('email'),obs)
                            mensagens.definir_mensagem("sucesso", "formulario_financeiro", f"{label} cadastrado")

                        except Exception as e: 
                            mensagens.definir_mensagem("erro", "formulario_financeiro", str(e))
                        
                        st.rerun()
                            
            else:
                st.text("Não há contas abertas ou parciais neste grupo.")
                
    except Exception as e:
        mensagens.definir_mensagem("erro", "formulario", f"Não foi possível cadastrar o {label}: {str(e)}") 
        st.rerun()

mensagens.exibir_mensagem("tabela_contas_pagamento")           
try:        
    st.subheader("Contas de Pagamento")
    contas_pagamento = conta_financeira_service.listar_contas_por_tipo(TipoContaFinanceira.PAGAR.name)
    df_contas_pagamento = pd.DataFrame(contas_pagamento)
    df_contas_pagamento["tipo"] = df_contas_pagamento["tipo"].map(lambda x: TipoContaFinanceira[x].value)
    df_contas_pagamento["origem"] = df_contas_pagamento["origem"].map(lambda x: OrigemContaFinanceira[x].value)
    df_contas_pagamento["status"] = df_contas_pagamento["status"].map(lambda x: StatusDaContaFinanceira[x].value)
    df_contas_pagamento["criado_em"] = df_contas_pagamento["criado_em"].map(lambda x: x.strftime("%d/%m/%Y - %H:%M:%S"))
    pagamento_selecao = st.dataframe(df_contas_pagamento, width='stretch', hide_index=True, selection_mode= "single-row", on_select="rerun")
    
    if st.button("Cancelar Pagamento selecionado"):
        if pagamento_selecao.selection.rows:
            indice = pagamento_selecao.selection.rows[0]
            conta_pagamento_id = contas_pagamento[indice]["id"]
            try:
                financeiro_service.cancelar_conta_manual(conta_pagamento_id)
                mensagens.definir_mensagem("sucesso", "tabela_contas_pagamento",  "Conta cancelar com sucesso!")
            except Exception as e: 
                mensagens.definir_mensagem("erro", "tabela_contas_pagamento",  "Não foi possível cancelar a Conta: " + str(e))
        else:
            mensagens.definir_mensagem("cuidado", "tabela_contas_pagamento",  "Selecione uma Conta na tabela")
        st.rerun()
except Exception as e:
    mensagens.definir_mensagem("cuidado", "tabela_contas_pagamento", "Não foi possível carregar contas de pagamento: "+str(e))
    st.rerun()

mensagens.exibir_mensagem("tabela_contas_recebimento")           

try:        
    st.subheader("Contas de Recebimento")
    contas_recebimento = conta_financeira_service.listar_contas_por_tipo(TipoContaFinanceira.RECEBER.name)
    df_contas_recebimento = pd.DataFrame(contas_recebimento)
    df_contas_recebimento["tipo"] = df_contas_recebimento["tipo"].map(lambda x: TipoContaFinanceira[x].value)
    df_contas_recebimento["origem"] = df_contas_recebimento["origem"].map(lambda x: OrigemContaFinanceira[x].value)
    df_contas_recebimento["status"] = df_contas_recebimento["status"].map(lambda x: StatusDaContaFinanceira[x].value)
    df_contas_recebimento["criado_em"] = df_contas_recebimento["criado_em"].map(lambda x: x.strftime("%d/%m/%Y - %H:%M:%S"))
    recebimento_selecao = st.dataframe(df_contas_recebimento, width='stretch', hide_index=True, selection_mode= "single-row", on_select="rerun")
    if st.button("Cancelar Recebimento selecionado"):
        if recebimento_selecao.selection.rows:
            indice = recebimento_selecao.selection.rows[0]
            conta_recebimento_id = contas_recebimento[indice]["id"]
            try:
                financeiro_service.cancelar_conta_manual(conta_recebimento_id)
                mensagens.definir_mensagem("sucesso", "tabela_contas_recebimento",  "Conta cancelada com sucesso!")
            except Exception as e: 
                mensagens.definir_mensagem("erro", "tabela_contas_recebimento",  "Não foi possível cancelar a Conta: " + str(e))
        else:
            mensagens.definir_mensagem("cuidado", "tabela_contas_recebimento",  "Selecione uma Conta na tabela")
        st.rerun()
except Exception as e:
    mensagens.definir_mensagem("cuidado", "tabela_contas_recebimento", "Não foi possível carregar contas: "+str(e))
    st.rerun()

    
mensagens.exibir_mensagem("tabela_financeiro")
try:  
    st.subheader("Histórico financeiro")
    df_historico = pd.DataFrame(financeiro_service.listar_movimentacoes_financeira())
    df_historico["tipo"] = df_historico["tipo"].map(lambda x: TipoMovimentacaoFinanceira[x].value)
    df_historico["conta_tipo"] = df_historico["conta_tipo"].map(lambda x: TipoContaFinanceira[x].value)
    df_historico["forma"] = df_historico["forma"].map(lambda x: FormaPagamento[x].value)
    df_historico["ocorrido_em"] = df_historico["ocorrido_em"].map(lambda x: x.strftime("%d/%m/%Y - %H:%M:%S"))
    st.dataframe(df_historico, width='stretch', hide_index=True)
except Exception as e: 
    mensagens.definir_mensagem("cuidado", "tabela_financeiro", "Não foi possível carregar histórico financeiro: "+str(e))