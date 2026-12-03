import streamlit as st
import pandas as pd
from utils import auth
from enums.modo_formulario import ModoFormulario
from services import  categoria_service
from utils import mensagens
import traceback

st.set_page_config(page_title="Cadastros | Distribuidora ERP", layout="wide")

auth.exibir_autenticacao()

def obter_dados_formulario(
    nome, descricao, ativo=None
):
    return {
        "nome": nome.strip() if nome else None,
        "descricao": descricao.strip() if descricao else None,
        "ativo": ativo
    }

st.title("Categorias")

st.subheader("Formulário Categorias")

if st.button("Nova Categorias"):
    st.session_state["categoria_edicao"] = None
    st.rerun()
    
categoria_selecionada = st.session_state.get("categoria_edicao")

modo_formulario = ModoFormulario.CADASTRAR if categoria_selecionada is None else ModoFormulario.EDITAR

categorias = categoria_service.listar_categorias()

with st.form("categoria_form", clear_on_submit=True):
    mensagens.exibir_mensagem("formulario")
    

    a, b = st.columns(2)

    nome = a.text_input(
        "Nome da categoria *",
        value=categoria_selecionada["nome"] if categoria_selecionada else ""
    )
    
    ativo = True
    if(modo_formulario == ModoFormulario.EDITAR):
        ativo_atual = categoria_selecionada["ativo"]
        opcoes_ativo = [True, False]
        ativo = b.selectbox("Ativo",
                    options=opcoes_ativo,
                    index= opcoes_ativo.index(ativo_atual))
        
    descricao = a.text_area(
        "Descrição da categoria",
        value=categoria_selecionada["descricao"] if categoria_selecionada else ""
    )

    
    ok = st.form_submit_button(modo_formulario.value + " categoria")
    
    if ok:
        try:
            dados = obter_dados_formulario(nome, descricao, ativo)
            categoria_id = categoria_selecionada["id"] if categoria_selecionada else None
            
            categoria_service.salvar_categoria(dados, categoria_id)
            
            if modo_formulario == ModoFormulario.CADASTRAR:
                mensagens.definir_mensagem("sucesso", "formulario", "Categoria cadastrada com sucesso!")
                
            elif modo_formulario == ModoFormulario.EDITAR:
                st.session_state["categoria_edicao"] = None
                modo_formulario = ModoFormulario.CADASTRAR
                mensagens.definir_mensagem("sucesso", "formulario", "Categoria editada com sucesso!")
                
            st.rerun()
            
        except Exception as e: 
            mensagens.definir_mensagem("erro", "formulario", str(e))
            traceback.print_exc()
            st.rerun()

mensagens.exibir_mensagem("tabela")
    
st.subheader("Categorias cadastradas")
try: 
    df = pd.DataFrame(categorias)
    selecao = st.dataframe(df, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row")

except Exception as e: 
    mensagens.definir_mensagem("erro","tabela", "Erro ao carregar tabela: "+ str(e))

btn_editar_categoria = st.button("Editar categoria selecionada") 

if btn_editar_categoria:
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]

        st.session_state["categoria_edicao"] = categorias[indice]
        modo_formulario = ModoFormulario.EDITAR
    else:
        mensagens.definir_mensagem("cuidado", "tabela", "Selecione uma categoria na tabela")
        
    st.rerun()
            
if st.button("Excluir categoria selecionada"):
    if selecao.selection.rows:
        indice = selecao.selection.rows[0]
        categoria_id = categorias[indice]["id"]
        try:
            categoria_service.deletar_categoria(categoria_id)
            mensagens.definir_mensagem("sucesso", "tabela",  "Categoria deletada com sucesso!")
        except Exception as e: 
            mensagens.definir_mensagem("erro", "tabela",  "Não foi possível deletar a categoria: " + str(e))
    else:
        mensagens.definir_mensagem("cuidado","tabela",  "Selecione uma categoria na tabela")
        
    st.rerun()
