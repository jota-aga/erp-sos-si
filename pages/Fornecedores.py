import streamlit as st
import pandas as pd
from utils import auth, mensagens
from enums.modo_formulario import ModoFormulario
from services import fornecedor_service
from entities.fornecedor import Fornecedor

auth.exibir_autenticacao()

modo_formulario = ModoFormulario.CADASTRAR
fornecedor = None
fornecedor_selecionado = st.session_state.get("fornecedor_edicao")

def iniciar_novo_fornecedor():
    fornecedor = Fornecedor()
    fornecedor.ativo = True
    
    return fornecedor

def iniciar_edicao_fornecedor():
    fornecedor = Fornecedor()
    fornecedor.id = fornecedor_selecionado["id"]
    fornecedor.razao_social = fornecedor_selecionado["razao_social"]
    fornecedor.nome_fantasia = fornecedor_selecionado["nome_fantasia"]
    fornecedor.documento = fornecedor_selecionado["documento"]
    fornecedor.telefone = fornecedor_selecionado["telefone"]
    fornecedor.email = fornecedor_selecionado["email"]
    fornecedor.ativo = fornecedor_selecionado["ativo"]
    
    return fornecedor

if fornecedor_selecionado:
    modo_formulario = ModoFormulario.EDITAR
    fornecedor = iniciar_edicao_fornecedor()
else:
    modo_formulario = ModoFormulario.CADASTRAR
    fornecedor = iniciar_novo_fornecedor()
    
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
    
    fornecedor.razao_social = st.text_input("Razão social *", 
                          value= fornecedor.razao_social)
    
    fornecedor.nome_fantasia = st.text_input("Nome fantasia", 
                          value= fornecedor.nome_fantasia)
    
    a,b = st.columns(2); 
    
    fornecedor.documento = a.text_input("CNPJ", 
                          value= fornecedor.documento)
    
    fornecedor.telefone = b.text_input("Telefone", 
                          value= fornecedor.telefone)
    
    
    fornecedor.email = st.text_input("E-mail", 
                          value= fornecedor.email)
    
    if(modo_formulario == ModoFormulario.EDITAR):
        fornecedor.ativo = st.selectbox("Ativo", [True, False])
    
    if st.form_submit_button(modo_formulario.value + " Fornecedor"):
        try:
            fornecedor_service.salvar_fornecedor(fornecedor)
            
            if modo_formulario == ModoFormulario.CADASTRAR:
                mensagens.definir_mensagem("sucesso", "formulario", "Fornecedor cadastrado com sucesso!")
                            
            elif modo_formulario == ModoFormulario.EDITAR:
                st.session_state["fornecedor_edicao"] = None
                mensagens.definir_mensagem("sucesso", "formulario", "Fornecedor editado com sucesso!")
                
            st.rerun()
                
        except Exception as e:
            mensagens.definir_mensagem("erro", "formulario", f"Não foi possível {modo_formulario.value.lower()} o fornecedor: {str(e)}")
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
                
