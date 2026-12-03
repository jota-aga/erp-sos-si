import streamlit as st
import pandas as pd
from utils import auth, mensagens
from enums.tipo_unidade import TipoUnidade
from enums.tipo_cliente import TipoCliente
from enums.modo_formulario import ModoFormulario
from services import fornecedor_service

auth.exibir_autenticacao()

def obter_dados_formulario(razao_social, nome_fantasia, documento, telefone, email, ativo):
    return {
        "razao_social": razao_social.strip(),
        "nome_fantasia": nome_fantasia.strip() if nome_fantasia else None,
        "documento": documento.strip() if documento else None,
        "telefone": telefone.strip() if telefone else None,
        "email": email.strip() if email else None,
        "ativo": ativo
    }

fornecedor_selecionado = st.session_state.get("fornecedor_edicao")

modo_formulario = ModoFormulario.CADASTRAR if fornecedor_selecionado is None else ModoFormulario.EDITAR
    
fornecedores = fornecedor_service.listar_fornecedores()

st.title("Fornecedores")

st.subheader("Formulário Fornecedor")

if(modo_formulario == ModoFormulario.EDITAR):
    btn_novo_fornecedor = st.button("Novo Fornecedor")
    if btn_novo_fornecedor:
        st.session_state["fornecedor_edicao"] = None
        st.rerun()

with st.form("fornecedor_form", clear_on_submit=True):
    mensagens.exibir_mensagem("formulario")
    
    razao_social = st.text_input("Razão social *", 
                          value= fornecedor_selecionado["razao_social"] if fornecedor_selecionado else "")
    
    nome_fantasia = st.text_input("Nome fantasia", 
                          value= fornecedor_selecionado["nome_fantasia"] if fornecedor_selecionado else "")
    
    a,b = st.columns(2); 
    
    documento = a.text_input("CNPJ", 
                          value= fornecedor_selecionado["documento"] if fornecedor_selecionado else "")
    
    telefone = b.text_input("Telefone", 
                          value= fornecedor_selecionado["telefone"] if fornecedor_selecionado else "")
    
    
    email = st.text_input("E-mail", 
                          value= fornecedor_selecionado["email"] if fornecedor_selecionado else "")
    
    ativo = True
    if(modo_formulario == ModoFormulario.EDITAR):
        ativo = fornecedor_selecionado["ativo"]
        ativo = st.selectbox("Ativo", [True, False])
    
    if st.form_submit_button(modo_formulario.value + " fornecedor"):
        try:
            dados = obter_dados_formulario(razao_social, nome_fantasia, documento, telefone, email, ativo)
            fornecedor_id = fornecedor_selecionado["id"] if fornecedor_selecionado else None
            
            fornecedor_service.salvar_fornecedor(dados, fornecedor_id)
            
            if modo_formulario == ModoFormulario.CADASTRAR:
                mensagens.definir_mensagem("sucesso", "formulario", "Fornecedor cadastrado com sucesso!")
                            
            elif modo_formulario == ModoFormulario.EDITAR:
                st.session_state["fornecedor_edicao"] = None
                mensagens.definir_mensagem("sucesso", "formulario", "Fornecedor editado com sucesso!")
                
            st.rerun()
                
        except Exception as e:
            mensagens.definir_mensagem("erro", "formulario", "Não foi possível executar a ação: "+ str(e))
            st.rerun()
        
mensagens.exibir_mensagem("tabela")

st.subheader("Fornecedores cadastrados")

try: 
    df = pd.DataFrame(fornecedores)
    
    selecao = st.dataframe(df, width='stretch', hide_index=True, on_select="rerun", selection_mode="single-row")
except Exception as e: 
    mensagens.definir_mensagem("erro","tabela", str(e))
        
if st.button("Editar fornecedor selecionado"):
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]
    
        st.session_state["fornecedor_edicao"] = fornecedores[indice]
        modo_formulario = ModoFormulario.EDITAR
        
    else:
        mensagens.definir_mensagem("cuidado", "tabela", "Selecione um Fornecedor na tabela")
    
    st.rerun()
                
if st.button("Excluir Fornecedor selecionado"):
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]
        fornecedor_id = fornecedores[indice]["id"]
        try:
            fornecedor_service.deletar_fornecedor(fornecedor_id)
            mensagens.definir_mensagem("sucesso", "tabela",  "Fornecedor deletado com sucesso!")
        except Exception as e: 
            mensagens.definir_mensagem("erro", "tabela",  "Não foi possível deletar o Fornecedor: " + str(e))
    else:
        mensagens.definir_mensagem("cuidado", "tabela",  "Selecione um Fornecedor na tabela")
    
    st.rerun()
                
