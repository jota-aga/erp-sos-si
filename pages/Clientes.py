import streamlit as st
import pandas as pd
from utils import auth, mensagens
from enums.tipo_unidade import TipoUnidade
from enums.tipo_cliente import TipoCliente
from enums.modo_formulario import ModoFormulario
from services import cliente_service
import traceback

auth.exibir_autenticacao()

def obter_dados_formulario(nome, tipo, documento, telefone, email, endereco, ativo):
    return {
        "nome": nome.strip(),
        "tipo": tipo,
        "documento": documento.strip() if documento else None,
        "telefone": telefone.strip() if telefone else None,
        "email": email.strip() if email else None,
        "endereco": endereco.strip() if endereco else None,
        "ativo": ativo
    }
    
cliente_selecionado = st.session_state.get("cliente_edicao")

modo_formulario = ModoFormulario.EDITAR if cliente_selecionado else ModoFormulario.CADASTRAR
st.title("Clientes")

st.subheader("Formulário Cliente")

if modo_formulario == ModoFormulario.EDITAR:
    btn_novo_cliente = st.button("Novo Cliente")
    if(btn_novo_cliente):
        st.session_state["cliente_edicao"] = None
        st.rerun()
    
with st.form("cliente_form", clear_on_submit=True):
    mensagens.exibir_mensagem("formulario")
    
    nome = st.text_input("Nome / razão social *", value= cliente_selecionado["nome"] if cliente_selecionado else "")
    a,b = st.columns(2)
    
    tipos = [tipo.name for tipo in TipoCliente]
    tipo = a.selectbox("Tipo", tipos, index=tipos.index(cliente_selecionado["tipo"]) if cliente_selecionado else 0)
    
    documento = b.text_input("CNPJ / CPF", value=cliente_selecionado["documento"] if cliente_selecionado else "")
    
    a,b = st.columns(2)
    telefone = a.text_input("Telefone", value=cliente_selecionado["telefone"] if cliente_selecionado else "")
    email = b.text_input("E-mail", value=cliente_selecionado["email"] if cliente_selecionado else "")
    
    endereco = st.text_input("Endereço", value=cliente_selecionado["endereco"] if cliente_selecionado else "")
    
    ativo = True
    if modo_formulario == ModoFormulario.EDITAR:
        ativo = cliente_selecionado["ativo"]
        ativo = st.selectbox("Ativo", options=[True, False])
        
    if st.form_submit_button(modo_formulario.value+" cliente"):
        try:
            dados = obter_dados_formulario(nome, tipo, documento, telefone, email, endereco, ativo)
            cliente_id = cliente_selecionado["id"] if cliente_selecionado else None
            
            cliente_service.salvar_cliente(dados, cliente_id)
            
            if(modo_formulario == ModoFormulario.EDITAR):
                mensagens.definir_mensagem("sucesso", "formulario", "Cliente Editado com sucesso")
                st.session_state["cliente_edicao"] = None
                
            elif(modo_formulario == ModoFormulario.CADASTRAR):
                mensagens.definir_mensagem("sucesso", "formulario", "Cliente Cadastrado com sucesso")
            st.rerun()
            
        except Exception as e: 
            mensagens.definir_mensagem("erro", "formulario", str(e))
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
