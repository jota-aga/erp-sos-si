import streamlit as st
import pandas as pd
from utils import auth, mensagens
from enums.tipo_unidade import TipoUnidade
from enums.tipo_cliente import TipoCliente
from enums.modo_formulario import ModoFormulario
from services import cliente_service
from entities.cliente import Cliente 
import traceback

auth.exibir_autenticacao()
cliente_selecionado = st.session_state.get("cliente_edicao")
cliente = None
modo_formulario = ModoFormulario.CADASTRAR

def iniciar_novo_cliente():
    cliente = Cliente()
    cliente.nome = ""
    cliente.tipo = TipoCliente.PF.name
    cliente.documento = ""
    cliente.telefone = ""
    cliente.email = ""
    cliente.endereco = ""
    cliente.ativo = True
    
    return cliente

def iniciar_edicao_cliente():
    cliente = Cliente()
    cliente.id = cliente_selecionado["id"]
    cliente.nome = cliente_selecionado["nome"]
    cliente.tipo = cliente_selecionado["tipo"]
    cliente.documento = cliente_selecionado["documento"]
    cliente.telefone = cliente_selecionado["telefone"]
    cliente.email = cliente_selecionado["email"]
    cliente.endereco = cliente_selecionado["endereco"]
    cliente.ativo = cliente_selecionado["ativo"]
    
    return cliente

if(cliente_selecionado):
    modo_formulario = ModoFormulario.EDITAR
    cliente = iniciar_edicao_cliente()
    
else:
    modo_formulario = ModoFormulario.CADASTRAR
    cliente = iniciar_novo_cliente()
    
st.title("Clientes")

st.subheader("Formulário Cliente")

if modo_formulario == ModoFormulario.EDITAR:
    btn_novo_cliente = st.button("Novo Cliente")
    if(btn_novo_cliente):
        st.session_state["cliente_edicao"] = None
        st.rerun()
    
with st.form("cliente_form", clear_on_submit=True):
    mensagens.exibir_mensagem("formulario")
    
    cliente.nome = st.text_input("Nome / razão social *", value= cliente.nome)
    a,b = st.columns(2)
    
    tipos = [tipo.name for tipo in TipoCliente]
    cliente.tipo = a.selectbox("Tipo", tipos, index=tipos.index(cliente.tipo))
    
    cliente.documento = b.text_input("CNPJ / CPF", value=cliente.documento)
    
    a,b = st.columns(2)
    cliente.telefone = a.text_input("Telefone", value=cliente.telefone)
    cliente.email = b.text_input("E-mail", value=cliente.email)
    
    cliente.endereco = st.text_input("Endereço", value=cliente.endereco)
    
    if modo_formulario == ModoFormulario.EDITAR:
        cliente.ativo = st.selectbox("Ativo", options=[True, False])
        
    if st.form_submit_button(modo_formulario.value+" cliente"):
        try:
            cliente_service.salvar_cliente(cliente)
            
            if(modo_formulario == ModoFormulario.EDITAR):
                mensagens.definir_mensagem("sucesso", "formulario", "Cliente Editado com sucesso")
                st.session_state["cliente_edicao"] = None
                
            elif(modo_formulario == ModoFormulario.CADASTRAR):
                mensagens.definir_mensagem("sucesso", "formulario", "Cliente Cadastrado com sucesso")
            st.rerun()
            
        except Exception as e: 
            mensagens.definir_mensagem("erro", "formulario", f"Não foi possível {modo_formulario.value.lower()} o cliente: {str(e)}")
            print(traceback.print_exc())
            st.rerun()
            
mensagens.exibir_mensagem("tabela")

try: 
    clientes = cliente_service.listar_clientes()
    df = pd.DataFrame(clientes)
    
    selecao = st.dataframe(df, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row")
        
    if st.button("Editar Cliente selecionado"):
        if selecao.selection.rows:
            indice = selecao.selection.rows[0]
    
            st.session_state["cliente_edicao"] = clientes[indice]
            modo_formulario = ModoFormulario.EDITAR
            st.rerun()
        else:
            mensagens.definir_mensagem("cuidado", "tabela", "Selecione um Cliente na tabela")
            
        st.rerun()
                
    if st.button("Excluir Cliente selecionado"):
        if selecao.selection.rows:
            indice = selecao.selection.rows[0]
            cliente_id = clientes[indice]["id"]
            try:
                cliente_service.deletar_cliente(cliente_id)
                mensagens.definir_mensagem("sucesso", "tabela",  "Cliente deletado com sucesso!")
            except Exception as e: 
                mensagens.definir_mensagem("erro", "tabela",  "Não foi possível deletar o Cliente: " + str(e))
        else:
            mensagens.definir_mensagem("cuidado", "tabela",  "Selecione um Cliente na tabela")
        st.rerun()
                    
except Exception as e: 
    mensagens.definir_mensagem("erro","tabela", str(e))
    st.rerun()
